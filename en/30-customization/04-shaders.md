# Custom shaders and effects

`[effects]` runs external WGSL post-processing pipelines over the composited scene. Corvnox ships one built-in (`x-trail`); user and third-party shaders load from the shader directory without code execution or FFI.

## Configuration

```toml
[effects]
enabled = true
shaders = ["x-trail"]       # ordered; max 16 names, [] = zero cost
# shader_dir = "/path/to/shaders"  # default XDG config dir (below)
allow_user_shaders = true   # false ignores user dir and absolute paths; built-ins still load
animation_step_ms = 8       # 1..=1000
```

- Names are one path-free token of `[A-Za-z0-9._-]` (1..=64 chars), without `/`, `\` or `..`.
- Default `shader_dir`: `$XDG_CONFIG_HOME/corvnox/shaders` or `$HOME/.config/corvnox/shaders`.
- `enabled = false` or `shaders = []` loads nothing and performs zero GPU work.

## Installing user shaders

- One folder per effect is the recommended layout: `shaders/<name>/<name>.pipeline` plus its `<shader>.wgsl` files in the same folder (`shader_dir` can point to another directory; absolute `.pipeline` paths work only with `allow_user_shaders = true`).
- Flat legacy `<name>.pipeline`/`<shader>.wgsl` files in the shader root still load. Resolution: folder bundle `<name>/<name>.pipeline`, flat `<name>.pipeline`, then embedded built-ins; each shader resolves next to the pipeline, in `shader_dir`, then built-ins.
- Limits: at most 64 pipelines per load, 256 KiB per file, valid UTF-8, regular files only (symlinks rejected), 4096 bytes per pipeline line. Invalid pipelines or WGSL shaders are skipped with a warning; the host never panics.
- Security: `.pipeline` and `.wgsl` are bounded data; there is no script execution, file/network access or FFI. WGSL is validated by wgpu/naga; compile failures disable that shader.

## Pipeline format

```text
# comments start with '#'; blank lines are ignored
textures a b persist        # optional scratch textures: a, b, persist
var float GAIN 1.5          # top-level typed variable
startgroup                  # up to 16 groups
  shaders glow              # 1..=8 shader names
  animation_start cursor-trail-move|bell
  animation_stop 720        # <ms>, <event> or never
  animation_step 8          # 1..=1000 ms
  animation_curve ease-out
  animation_toggle user:demo
  animation_duration 500    # 1..=86400000 ms
  animation_reverse no      # yes | no | <ms>
  animation_loops 1         # 0 loops forever, 1..=1000
  var float GAIN 2.0        # group var overrides top level
  output_texture default    # default | a | b | persist
endgroup
```

- `attach` (inside a group, not the first) mirrors the previous group's active state.
- Events: `cursor-trail-move`, `bell`, `focus-in`, `focus-out`, `user:<name>` (`name` is `[A-Za-z0-9._-]`, max 64).
- Variables accept `float`, `int`, `uint`, `bool`, `float2/3/4`, `vec2/3/4`; limits are 64 per scope, 256 per pipeline and 8 events per directive line.
- Curves: `linear`, `ease`, `ease-in`, `ease-out`, `ease-in-out`, `step-start`, `step-end`, `cubic-bezier(x1,y1,x2,y2)` (x1/x2 in 0..=1), `steps(n[, start|end|jump-start|jump-end])`.

## WGSL contract

- The host prepends a prelude defining `FxData`, the `fx` uniform, textures `fx_backbuffer`, `fx_a`, `fx_b`, `fx_persist`, `fx_sampler`, the fullscreen vertex shader and the fragment wrapper.
- `fx` fields: `viewport_size_pixels`, `timestamp`, `animation_progress`, `animation_elapsed`, `cursor_color`, `cursor_trail_color`, `mouse_pos`, `cursor_trail_edge`, `cursor_trail_prev_edge`, `cursor_trail_change_time`.
- Sampling helpers: `fx_sample_backbuffer(uv)`, `fx_sample_a(uv)`, `fx_sample_b(uv)`, `fx_sample_persist(uv)`; `fx_unpremultiply`/`fx_premultiply` for direct texture access.
- Each shader defines:

```wgsl
fn effect_main(color: vec4<f32>, pos: vec2<f32>, uv: vec2<f32>) -> vec4<f32>
```

`color` is straight-alpha RGBA at `uv`, `pos` is in pixels, `uv` is `0..1` with a top-left origin. Return straight-alpha RGBA; the prelude premultiplies on write. A `const NAME: <type> = ...` declaration is replaced by a matching pipeline `var` (the group value wins over top level).

## Minimal example

`shaders/sepia/sepia.pipeline`:

```text
startgroup
    shaders sepia
endgroup
```

`shaders/sepia/sepia.wgsl`:

```wgsl
fn effect_main(color: vec4<f32>, pos: vec2<f32>, uv: vec2<f32>) -> vec4<f32> {
    let gray = dot(color.rgb, vec3<f32>(0.299, 0.587, 0.114));
    return vec4<f32>(vec3<f32>(gray * 1.07, gray * 0.94, gray * 0.74), color.a);
}
```

## Built-in `x-trail`

`x-trail` is the WGSL port of x-lightning: a jagged electric cursor trail with forks, afterglow and sparks. It starts on `cursor-trail-move` and stops after 720 ms; it needs cursor movement (the host emits the event when the visible cursor cell changes). Tunables are pipeline vars prefixed `BOLT_*` and `SPARK_*` (for example `BOLT_DURATION`, `BOLT_JAGGEDNESS`, `SPARK_OPACITY`).
