# Validate human-readable evidence cards and regenerate the coverage table.
require 'json'
require 'yaml'
root = File.expand_path('..', __dir__)
Dir.chdir(root)
docs = File.readlines('data/sources.jsonl').map { |s| JSON.parse(s) }.to_h { |r| [r['id'],r] }
conflicts = File.read('data/conflicts.md')
cards = Dir['data/evidence/*.yaml'].sort.map do |file|
  c = YAML.safe_load(File.read(file))
  id = c.fetch('id')
  raise "Wrong filename #{file}" unless File.basename(file, '.yaml') == id
  s = c.fetch('sources')
  raise "Missing source #{id}" unless s.any? && s.uniq == s && (s - docs.keys).empty?
  rc = c.fetch('reconstruction')
  level = rc.fetch('evidence_level')
  raise "Primary source #{id}" unless c['primary_source'] == s.first && docs.fetch(s.first)['evidence_level'] == level
  raise "Placeholder fields #{id}" if [rc['material'],rc['geometry'],c['current_state'],c['unresolved']].any? { |x| x.to_s.empty? }
  raise "Confidence #{id}" unless (0.0..1.0).cover?(c['confidence'])
  dim = rc.fetch('dimensions')
  if %w[width_m height_m depth_m].any? { |key| !dim.fetch(key).nil? }
    raise "Dimensions lack support #{id}" unless s.include?(dim['source']) && dim['method']
  end
  c.fetch('conflicts').each do |href|
    raise "Broken evidence link #{href}" unless href.start_with?('../conflicts.md#') && conflicts.include?('id="'+href.split('#').last+'"')
  end
  c
end
raise 'No cards' if cards.empty?
counts = cards.map { |c| c['reconstruction']['evidence_level'] }.group_by(&:itself).transform_values(&:size)
out = ["# 构件证据覆盖与缺口", "", "共 #{cards.length} 个候选构件组，按主形制的依据计数。左右对称件、成组动物和连续栏杆各按一组。保留争议卡，不计假想内部零件。下表衡量证据卡覆盖，不能当作日后网格占比、复原准确率或完工率。", "", '| 等级 | 组数 | 占比 |', '| --- | ---: | ---: |']
{'A'=>'遗存可见部分','B'=>'早期图像可辨形制','C'=>'研究或机构说明','D'=>'推演复原'}.each do |code,name|
  n = counts.fetch(code,0)
  out << "| #{code} · #{name} | #{n} | #{format('%.1f',100.0*n/cards.size)}% |"
end
supported = counts.fetch('A',0)+counts.fetch('B',0)
active = cards.select { |c| c['model'] }
axes = active.flat_map { |c| c['model'].fetch('boxes').values.flat_map { |b| b.fetch('levels').values } }.group_by(&:itself).transform_values(&:size)
extra = active.sum { |c| c['model'].fetch('additional_dimensions',{}).size }
out << "\nA/B 合计 #{supported} 组，占 #{format('%.1f',100.0*supported/cards.size)}%。白模采用 #{active.size} 组。主形制等级与尺寸分开。即使形制直接可见，厚度、排列、补全部位也可能采用 D 级推演复原。"
out << "\n按控制框各轴计，A 级 #{axes.fetch('A',0)} 项、B 级 #{axes.fetch('B',0)} 项、D 级 #{axes.fetch('D',0)} 项。另列照片换算与管端补充量 #{extra} 项。详见[尺寸表](dimensions.md)及[两种状态的网格分级](review-checks.md)。"
out << File.read('docs/gaps.md')
out += ['## 逐件索引','','表内来源编号链接到原资料。点击构件名可查看卡片中的残存、材质、待核项与其余资料。置信度为项目分档，规则见[方法](methodology.md)。','','| 构件组 | 主等级 | 置信度 | 主要来源 | 待核项 |','| --- | --- | ---: | --- | --- |']
cards.each do |card|
  code = card['primary_source']
  suffix = card['status']=='hold' ? '（暂缓）' : ''
  out << "| [#{card['name_zh']}](../data/evidence/#{card['id']}.yaml)#{suffix} | #{card['reconstruction']['evidence_level']} | #{format('%.2f',card['confidence'])} | [#{code}](#{docs[code]['url']}) | #{card['unresolved']} |"
end
File.write('docs/coverage.md',out.join("\n")+"\n")
puts "#{cards.size} cards #{counts} OK"
