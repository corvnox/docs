# Shaders y efectos personalizados

`[effects]` ejecuta pipelines WGSL externos de post-proceso sobre la escena compuesta. Corvnox trae un built-in (`x-trail`); shaders propios y de terceros se cargan desde el directorio de shaders sin ejecución de código ni FFI.

## Configuración

```toml
[effects]
enabled = true
shaders = ["x-trail"]       # ordenados; máx 16 nombres, [] = coste cero
# shader_dir = "/ruta/a/shaders"  # por defecto dir XDG (abajo)
allow_user_shaders = true   # false ignora dir de usuario y rutas absolutas; built-ins siguen
animation_step_ms = 8       # 1..=1000
```

- Los nombres son un token sin ruta de `[A-Za-z0-9._-]` (1..=64 chars), sin `/`, `\` ni `..`.
- `shader_dir` por defecto: `$XDG_CONFIG_HOME/corvnox/shaders` o `$HOME/.config/corvnox/shaders`.
- `enabled = false` o `shaders = []` no carga nada y no hace trabajo GPU.

## Instalar shaders de usuario

- Layout recomendado, una carpeta por efecto: `shaders/<nombre>/<nombre>.pipeline` más sus `<shader>.wgsl` en la misma carpeta (`shader_dir` puede apuntar a otro directorio; rutas absolutas a `.pipeline` solo con `allow_user_shaders = true`).
- El formato plano heredado `<nombre>.pipeline`/`<shader>.wgsl` en la raíz del dir sigue cargando. Resolución: bundle `<nombre>/<nombre>.pipeline`, plano `<nombre>.pipeline`, luego built-ins embebidos; cada shader se resuelve junto al pipeline, en `shader_dir`, luego en built-ins.
- Límites: como máximo 64 pipelines por carga, 256 KiB por archivo, UTF-8 válido, solo archivos regulares (symlinks rechazados), 4096 bytes por línea de pipeline. Pipelines o shaders WGSL inválidos se omiten con aviso; el host nunca paniquea.
- Seguridad: `.pipeline` y `.wgsl` son datos acotados; no hay ejecución de scripts, acceso a archivos/red ni FFI. wgpu/naga valida el WGSL; fallos de compilación desactivan ese shader.

## Formato `.pipeline`

```text
# los comentarios empiezan con '#'; líneas vacías se ignoran
textures a b persist        # texturas scratch opcionales: a, b, persist
var float GAIN 1.5          # variable tipada top-level
startgroup                  # hasta 16 grupos
  shaders glow              # 1..=8 nombres de shader
  animation_start cursor-trail-move|bell
  animation_stop 720        # <ms>, <evento> o never
  animation_step 8          # 1..=1000 ms
  animation_curve ease-out
  animation_toggle user:demo
  animation_duration 500    # 1..=86400000 ms
  animation_reverse no      # yes | no | <ms>
  animation_loops 1         # 0 buclea siempre, 1..=1000
  var float GAIN 2.0        # el var de grupo pisa al top-level
  output_texture default    # default | a | b | persist
endgroup
```

- `attach` (dentro de un grupo, no el primero) espeja el estado activo del grupo anterior.
- Eventos: `cursor-trail-move`, `bell`, `focus-in`, `focus-out`, `user:<nombre>` (`nombre` es `[A-Za-z0-9._-]`, máx 64).
- Variables: `float`, `int`, `uint`, `bool`, `float2/3/4`, `vec2/3/4`; límites 64 por ámbito, 256 por pipeline y 8 eventos por línea de directiva.
- Curvas: `linear`, `ease`, `ease-in`, `ease-out`, `ease-in-out`, `step-start`, `step-end`, `cubic-bezier(x1,y1,x2,y2)` (x1/x2 en 0..=1), `steps(n[, start|end|jump-start|jump-end])`.

## Contrato WGSL

- El host antepone un preludio que define `FxData`, el uniform `fx`, las texturas `fx_backbuffer`, `fx_a`, `fx_b`, `fx_persist`, `fx_sampler`, el vertex shader fullscreen y el wrapper de fragmento.
- Campos de `fx`: `viewport_size_pixels`, `timestamp`, `animation_progress`, `animation_elapsed`, `cursor_color`, `cursor_trail_color`, `mouse_pos`, `cursor_trail_edge`, `cursor_trail_prev_edge`, `cursor_trail_change_time`.
- Helpers de muestreo: `fx_sample_backbuffer(uv)`, `fx_sample_a(uv)`, `fx_sample_b(uv)`, `fx_sample_persist(uv)`; `fx_unpremultiply`/`fx_premultiply` para acceso directo a texturas.
- Cada shader define:

```wgsl
fn effect_main(color: vec4<f32>, pos: vec2<f32>, uv: vec2<f32>) -> vec4<f32>
```

`color` es RGBA straight-alpha en `uv`, `pos` va en píxeles, `uv` va de `0..1` con origen arriba-izquierda. Devolver RGBA straight-alpha; el preludio premultiplica al escribir. Una declaración `const NAME: <tipo> = ...` se reemplaza por el `var` del pipeline con ese nombre (gana el valor de grupo sobre el top-level).

## Ejemplo mínimo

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

`x-trail` es el port WGSL de x-lightning: estela eléctrica dentada del cursor con forks, afterglow y chispas. Arranca con `cursor-trail-move` y para a los 720 ms; requiere movimiento del cursor (el host emite el evento cuando cambia la celda visible del cursor). Sus tunables son vars de pipeline con prefijo `BOLT_*` y `SPARK_*` (por ejemplo `BOLT_DURATION`, `BOLT_JAGGEDNESS`, `SPARK_OPACITY`).
