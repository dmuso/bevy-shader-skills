# Bevy Shader Integration Guide (0.15 / 0.16+)

How to wire WGSL shaders and the `bevy_shader_coding` helper modules into a Bevy (Rust) project.

## 1. Choosing the Right Shader Entry Point

| Use Case | Bevy Trait / Pass | Vertex Output Import | Uniform Bind Group |
|---|---|---|---|
| 3D lit/unlit mesh material | `Material` + `MaterialPlugin<T>` | `#import bevy_pbr::forward_io::VertexOutput` | `@group(2) @binding(N)` |
| 2D mesh / sprite / UI effect | `Material2d` + `Material2dPlugin<T>` | `#import bevy_sprite::mesh2d_vertex_output::VertexOutput` | `@group(2) @binding(N)` |
| Fullscreen procedural / raymarching | Fullscreen `Material2d` quad (quick) or custom `ViewNode` with `FullscreenVertexOutput` | `bevy_sprite::mesh2d_vertex_output::VertexOutput` or `bevy_core_pipeline::fullscreen_vertex_shader::FullscreenVertexOutput` | `@group(2)` (Material2d) or `@group(0)` (custom post-process) |
| Extended PBR (`StandardMaterial`) | `MaterialExtension` + `ExtendedMaterial<StandardMaterial, T>` | `bevy_pbr::pbr_fragment::pbr_input_from_standard_material` | `@group(2) @binding(100+)` |

## 2. Built-in Bevy View & Time Bindings

Instead of Shadertoy's `iTime`, `iFrame`, or `iResolution`, import Bevy's built-in view bindings:

```wgsl
// For 3D Materials:
#import bevy_pbr::mesh_view_bindings::{globals, view}
// globals.time        -> elapsed seconds (f32)
// globals.delta_time  -> frame delta seconds (f32)
// globals.frame_count -> frame index (u32)
// view.world_position -> camera world position (vec3<f32>)

// For 2D Materials:
#import bevy_sprite::mesh2d_view_bindings::{globals, view}
```

## 3. Coordinate Systems & UV Conventions

- **3D World Space**: Right-handed, **+Y up**, **-Z forward**, **+X right**.
- **UV Space**: `(0, 0)` is **top-left** and **+Y points downward** (Vulkan / Metal / WebGPU convention).
  - Use `uv_bevy_y_up(in.uv, resolution)` from `bevy_shader_coding::camera` to get Shadertoy-style aspect-corrected centered coordinates with **+Y up**.
- **Clip Space Depth**: Bevy uses **reverse-Z** (`1.0` at near plane, `0.0` at far plane) for 3D perspective cameras.

## 4. Linear HDR & Tonemapping Pipeline

Bevy's render pipeline operates in **linear HDR color space** and applies the camera's `Tonemapping` component (e.g. `Tonemapping::TonyMcMapface`, `Tonemapping::AgX`, `Tonemapping::AcesFitted`) plus sRGB surface encoding automatically at the end of the render graph.

- **Inside `Material` / `Material2d`**: Output **linear HDR** directly. Do **not** call `tonemap_agx` or `linear_to_srgb` inside a normal Bevy material, or you will double-tonemap and wash out colors.
- **Decoding hand-picked sRGB colors**: In Rust, pass `LinearRgba` (or call `.to_linear()`) in your uniform struct. In WGSL, decode literal sRGB colors with `srgb_to_linear()`.
- **Standalone / un-tonemapped passes**: Only use `tonemap_agx`, `tonemap_aces`, `linear_to_srgb`, and `dither_tpdf` when writing to a custom non-tonemapped target or when `Tonemapping::None` is explicitly set.

## 5. Using `bevy_shader_coding::*` Modules in Bevy (`naga_oil`)

Two options:

1. **Register modules with Bevy's `naga_oil` asset loader** (recommended for multi-shader projects):
   Use `bevy::asset::load_internal_asset!` (or load via `AssetServer` at startup) for the `.wgsl` files in `wgsl/`. Because every file starts with `#define_import_path bevy_shader_coding::<module>`, any shader can immediately write:
   ```wgsl
   #import bevy_shader_coding::noise::{fbm2d, voronoi2d}
   #import bevy_shader_coding::sdf3d::{sd_round_box}
   ```
2. **Bundle into a single standalone `.wgsl` asset** (zero Rust registration boilerplate):
   ```sh
   python3 skills/bevy-shader-coding/scripts/wgsl_tools.py bundle my_shader.wgsl -o assets/shaders/my_shader.wgsl
   ```

## 6. Uniform Buffer Alignment (WebGPU / WGSL Strictness)

WGSL uniform buffers require **16-byte alignment** for structs and **16-byte alignment** for `vec3<f32>` / `vec4<f32>` fields. On WebGPU (WASM targets), any struct whose total size is not a multiple of 16 bytes or has mismatched padding will fail pipeline creation.

- Prefer `vec4<f32>` (or `LinearRgba` in Rust) over `vec3<f32>` in uniform structs.
- Pack trailing `f32` / `u32` fields into groups of 4 (16 bytes), or add explicit `_pad: f32` / `_pad: vec2<f32>` fields in both Rust (`#[derive(ShaderType)]`) and WGSL.
- Use `encase::ShaderType` (re-exported as `bevy::render::render_resource::ShaderType`) so Bevy validates and pads uniform layouts automatically on the Rust side.
