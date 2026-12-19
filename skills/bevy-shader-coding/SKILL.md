---
name: bevy-shader-coding
description: >-
  Create, debug, optimize, port, and explain procedural shaders for Bevy 0.20 (Rust), written in
  WESL/WGSL. Use for Bevy Material, Material2d, MaterialExtension, FullscreenMaterial post-process
  passes, SDF raymarching, procedural textures, terrain, water, volumetric effects, lighting, and
  porting GLSL/Shadertoy shaders to Bevy. Includes a naga-validated shader library, bundler,
  linter, starter templates, and graphics math references.
license: MIT
metadata:
  tags:
    - bevy
    - rust
    - wesl
    - wgsl
    - shader
    - wgpu
    - naga
    - procedural-art
    - raymarching
    - sdf
  category: development
---

# Bevy Shader Coding (Rust + WESL/WGSL, Bevy 0.20.1)

Start from the intended visual, target Bevy pass type, and Rust/shader interface. Preserve existing `Material` / `Material2d` bind groups and uniform layouts unless a change is explicitly needed.

**Bevy 0.20 uses WESL** (a WGSL superset) and removed the `naga_oil` preprocessor. Shaders are `.wesl` files that use `import ...;` statements instead of `#import`. Plain `.wgsl` files without preprocessor directives still load. Details: [references/bevy-shader-integration.md](references/bevy-shader-integration.md).

## 1. Choose the Right Bevy Shader Type

- **3D Mesh Surface (`Material`)**: Derive `AsBindGroup`; `ShaderRef` comes from `bevy::shader::ShaderRef`. Shader imports `bevy_pbr::render::forward_io::VertexOutput` and `bevy_pbr::render::mesh_view_bindings::{globals, view}`. Material uniforms: `@group(constants::MATERIAL_BIND_GROUP) @binding(N)`. Starter: `templates/material_3d/`.
- **2D Mesh (`Material2d`)**: `bevy::sprite_render::{Material2d, Material2dPlugin}`. Shader imports `bevy_sprite_render::mesh2d::vertex_output::VertexOutput` and `bevy_sprite_render::mesh2d::view_bindings::globals`. Starter: `templates/material_2d/`.
- **Fullscreen Procedural / Post-process (`FullscreenMaterial`)**: `bevy::core_pipeline::fullscreen_material::{FullscreenMaterial, FullscreenMaterialPlugin}`. The effect is a camera component (`Component + ExtractComponent + ShaderType`). Shader imports `bevy_core_pipeline::fullscreen_vertex_shader::FullscreenVertexOutput`; bindings at `@group(0)`: 0 previous-pass texture, 1 sampler, 2 component uniform. `globals` is not bound, so pass time in the component. Runs before tonemapping. Starter: `templates/fullscreen_raymarch/`.
- **Extended PBR (`StandardMaterial`)**: `bevy::pbr::{ExtendedMaterial, MaterialExtension}`; extension uniform at `@group(constants::MATERIAL_BIND_GROUP) @binding(100)`.

## 2. Workflow

1. **Search the library and references first.** From this skill directory:
   ```sh
   python3 scripts/wgsl_tools.py list
   python3 scripts/wgsl_tools.py search <terms>
   ```
2. **Use the library as WESL modules.** Copy `wesl/` to `assets/shaders/bevy_shader_coding/` and import from a shader in `assets/shaders/`:
   ```wesl
   import super::bevy_shader_coding::noise::{fbm2d, voronoi2d};
   ```
   Imports end with `;` and must come before any declaration. Or bundle into one standalone plain WGSL file with `scripts/wgsl_tools.py bundle`.
3. **Respect Bevy coordinates and color pipeline.**
   - **UVs**: `(0, 0)` top-left, **+Y down**. Use `uv_bevy_y_up(in.uv, resolution)` from the `camera` module for centered **+Y up** coordinates.
   - **World space**: Right-handed, **+Y up**, **-Z forward**.
   - **Color**: Output **linear HDR** from materials and `FullscreenMaterial` (it runs before tonemapping). Do not double-tonemap or gamma-encode.
4. **Wire debug views early.** Keep a `debug_mode: u32` uniform field (0 final, 1 SDF distance via `debug_distance`, 2 normals via `debug_normal`, 3 material IDs via `debug_id`, 4 raymarch steps via `debug_steps`).
5. **Validate before delivering.**
   ```sh
   python3 scripts/wgsl_tools.py bundle path/to/shader.wesl -o out.wgsl
   python3 scripts/wgsl_tools.py check path/to/shader.wesl
   ```
   `check` lints for GLSL leftovers, naga_oil syntax (`#import`, `#define_import_path`, `#{...}`), pre-0.20 Bevy shader module paths, hard-coded `@group(2)`, import ordering, and uniform alignment, then validates with `naga` if installed (`--require-naga` to enforce). Also run `cargo check` in the host Bevy crate.

## 3. WESL / WGSL & Bevy 0.20 Portability Rules

- **No naga_oil syntax**: no `#import`, `#define_import_path`, `#ifdef`, `#{CONST}`. Use `import ...;`, `@if(...)`, `constants::NAME`.
- **No GLSL leftovers**: `vec2<f32>` / `mat3x3<f32>`, `atan2(y, x)`, `inverseSqrt(x)`, `dpdx`/`dpdy`, `@fragment fn fragment(...)`.
- **Euclidean modulo**: WGSL `%` truncates; use `mod_f32` / `mod_v2` / `mod_v3` from the `common` module.
- **No function overloading & immutable parameters**: suffix names (`fbm2d`, `fbm3d`); copy parameters into `var` before mutating.
- **No ternary `? :`**: use `select(false_val, true_val, cond)` or `if / else`.
- **Bit-exact integer hashes only**: use the `hash` module (PCG). Never `fract(sin(dot(...)))`.
- **Uniform control flow**: compute `dpdx`, `dpdy`, `fwidth`, and implicit-LOD `textureSample` outside non-uniform branches and loops.
- **Uniform layout**: prefer `vec4<f32>` / `LinearRgba` over `vec3<f32>`; pad struct sizes to multiples of 16 bytes; mirror the layout in Rust with `#[derive(ShaderType)]`.
- **Safe math & reserved words**: `smoothstep(lo, hi, x)` with `lo < hi`; guard `sqrt`/`pow`/`normalize`; avoid reserved identifiers such as `target`, `ref`, `type`, `module`.

## 4. Reference Routing

| File | Read when |
|---|---|
| `references/bevy-shader-integration.md` | Bevy 0.20 WESL imports, module paths, `Material`/`Material2d`/`FullscreenMaterial`/`MaterialExtension`, `globals`, uniform layout, HDR |
| `references/wgsl-porting-cheatsheet.md` | porting GLSL / Shadertoy code to WGSL |
| `references/library-index.md` | browsing all 136 library functions across 15 `wesl/` modules |
| `references/subject-routing.md` | starting from a visual subject |
| `references/sdf-library-guide.md` | SDF exactness tiers, blends, repetition, deformation limits |
| `references/rendering-pipeline.md` | lighting rigs, shadows/AO, sky & fog, volumes, tonemapping, AA, performance |
| `references/noise-use-cases.md` | choosing noise types and fBm/ridged/billow/warp recipes |
| `references/procedural-buildings.md` | parcel IDs, massing, facades, city repetition |
| `references/terrain-production.md` | heightfields, valleys, material blending, terrain LOD |
| `references/water-quality.md` | waves, Fresnel, absorption, foam |
| `references/vegetation-habitats.md` | placing groves and understory |
| `references/forest-lod-temporal.md` | impostor LOD bands and temporal stability |
| `references/world-rendering.md` | large-scale world rendering |
| `references/material-sampling.md` | breaking up tiled materials |
| `references/frame-budgets.md` | GPU frame time and benchmarking |
| `references/cinematic-shots.md` | framing motion and camera continuity |
| `references/shader-workflow.md` | planning a complex shader end to end |
| `references/composition-and-debugging.md` | diagnosing visual defects |
| `references/formula-cookbook.md` | multi-step mathematical recipes |
| `references/formula-code-couples-sdf.md` | equation-to-code couples for SDFs |
| `references/formula-code-couples-terrain.md` | equation-to-code couples for terrain and atmosphere |
| `references/formula-code-couples-materials.md` | equation-to-code couples for masks, palettes, lighting |

## 5. Delivery

- Deliver Rust (`Material` / `Material2d` / `FullscreenMaterial` wiring) and `.wesl` shader source, with artistic controls in a uniform struct near the top.
- State the asset layout: library modules copied to `assets/shaders/bevy_shader_coding/` and imported with `super::`, or a bundled standalone file.
- Report lint and `naga` / `cargo check` results, approximations, and available `debug_mode` views.
