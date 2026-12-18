# 转场预留

`frames/` 收同机位自有模型首尾帧，`providers/` 将实现 `generate(first_frame, last_frame, prompt, duration)`，`output/` 放候选与带水印的成片。未配置服务时使用实时 3D 录屏。阶段 0 不传帧、不调生成服务、不产出历史影像。
