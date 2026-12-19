---
name: bevy-shader-coding
description: >-
  Create, debug, optimize, port, and explain procedural WGSL shaders for Bevy (Rust, 0.15/0.16+).
  Use for Bevy Material, Material2d, MaterialExtension, fullscreen/post-process passes, SDF
  raymarching, procedural textures, terrain, water, volumetric effects, lighting, and porting
  GLSL/Shadertoy shaders to Bevy WGSL. Includes a naga-validated WGSL library, bundler, linter,
  starter templates, and graphics math references.
license: MIT
metadata:
  tags:
    - bevy
    - rust
    - wgsl
    - shader
    - wgpu
    - naga
    - procedural-art
    - raymarching
    - sdf
  category: development
---

# Bevy Shader Coding (Rust + WGSL)

Start from the intended visual, target Bevy pass type, and Rust/WGSL interface. Preserve existing `Material` / `Material2d` bind groups and uniform layouts unless a change is explicitly needed.

## 1. Choose the Right Bevy Shader Type

Pick the lightest Bevy integration that fits the visual (details in [references/bevy-shader-integration.md](references/bevy-shader-integration.md)):

- **3D Mesh Surface (`Material`)**: Derive `AsBindGroup`, import `bevy_pbr::forward_io::VertexOutput` and `bevy_pbr::mesh_view_bindings::{globals, view}`. Bind uniforms at `@group(2) @binding(N)`. Starter: `templates/material_3d/`.
- **2D Mesh / Sprite / UI (`Material2d`)**: Derive `AsBindGroup`, import `bevy_sprite::mesh2d_vertex_output::VertexOutput` and `bevy_sprite::mesh2d_view_bindings::globals`. Bind uniforms at `@group(2) @binding(N)`. Starter: `templates/material_2d/`.
- **Fullscreen Procedural / Raymarching Canvas**: Use a fullscreen `Material2d` quad (zero render-graph boilerplate, hot-reloadable — starter: `templates/fullscreen_raymarch/`) or a custom `ViewNode` with `bevy_core_pipeline::fullscreen_vertex_shader::FullscreenVertexOutput` and `ViewTarget`.
- **Extended PBR (`StandardMaterial`)**: Use `ExtendedMaterial<StandardMaterial, MyExt>` and `MaterialExtension` when you want Bevy's full clustered PBR lighting, shadows, and IBL plus custom surface math.

## 2. Workflow

1. **Search the WGSL library and references first.** From this skill directory, run:
   ```sh
   python3 scripts/wgsl_tools.py list
   python3 scripts/wgsl_tools.py search <terms>
   ```
   Import helpers via Bevy's `naga_oil` preprocessor (`#import bevy_shader_coding::<module>::{...}`) or bundle them into a single standalone asset file.
2. **Respect Bevy coordinates and color pipeline.**
   - **UVs**: Bevy UVs are `(0, 0)` top-left, **+Y down**. Use `uv_bevy_y_up(in.uv, params.resolution)` from `bevy_shader_coding::camera` for centered **+Y up** coordinates.
   - **World space**: Right-handed, **+Y up**, **-Z forward**.
   - **Color / Tonemapping**: Bevy's pipeline runs in **linear HDR** and applies the camera's `Tonemapping` (AgX / ACES / TonyMcMapface) + sRGB output encoding automatically. Output linear HDR from `Material` / `Material2d` — do **not** double-tonemap or call `linear_to_srgb` unless writing a standalone un-tonemapped pass. Pass `LinearRgba` from Rust or decode literal sRGB with `srgb_to_linear()`.
3. **Wire debug views early.** Keep a `debug_mode: u32` uniform field (0 final, 1 SDF distance via `debug_distance`, 2 normals via `debug_normal`, 3 material IDs via `debug_id`, 4 raymarch steps via `debug_steps`). Verify shape, normals, and step budget before polishing detail.
4. **Validate before delivering.**
   ```sh
   python3 scripts/wgsl_tools.py bundle path/to/shader.wgsl -o out.wgsl
   python3 scripts/wgsl_tools.py check path/to/shader.wgsl
   ```
   If `naga` (`naga-cli`) is installed, `check` validates full WGSL parsing and type checking (add `--require-naga` to enforce compiler validation). Also run `cargo check` in the host Bevy crate to verify Rust `AsBindGroup` / `ShaderType` bindings.

## 3. WGSL & Bevy Portability Rules

- **No GLSL leftovers**: Use `vec2<f32>` / `vec3<f32>` / `mat3x3<f32>`, `globals.time`, `@fragment fn fragment(...) -> @location(0) vec4<f32>`, `atan2(y, x)`, `inverseSqrt(x)`, `dpdx`/`dpdy`.
- **Euclidean modulo**: WGSL `%` is truncated remainder (negative for negative inputs). Use `mod_f32` / `mod_v2` / `mod_v3` from `bevy_shader_coding::common` for tiling and domain repetition.
- **No function overloading & immutable parameters**: Suffix overloaded helpers (`dot2_v2`, `dot2_v3`, `fbm2d`, `fbm3d`). Copy parameters into `var` before mutating.
- **No ternary `? :`**: Use `select(false_val, true_val, cond)` (note reversed order!) or `if / else`.
- **Bit-exact integer hashes only**: Use PCG hashes from `bevy_shader_coding::hash` (`hash12`, `hash22`, `hash33`). Never use `fract(sin(dot(...)))`.
- **Uniform control flow**: Compute `dpdx`, `dpdy`, `fwidth`, and implicit-LOD `textureSample` **outside** non-uniform branches and loops (or use `textureSampleLevel`).
- **16-byte uniform alignment (WebGPU/WASM)**: Keep uniform structs 16-byte aligned. Prefer `vec4<f32>` / `LinearRgba` over `vec3<f32>` in `var<uniform>` structs, or pad explicitly in both Rust (`#[derive(ShaderType)]`) and WGSL.
- **Safe math & reserved words**: Keep `smoothstep(lo, hi, x)` with `lo < hi`, guard `sqrt`/`pow`/`normalize` against NaN, and avoid WGSL reserved identifiers (`target`, `ref`, `type`, `module`, `final`, `override`).

## 4. Reference Routing

Read only the references needed for the task:

| File | Read when |
|---|---|
| `references/bevy-shader-integration.md` | wiring `Material`, `Material2d`, `MaterialExtension`, `naga_oil` imports, `Globals`, alignment, and HDR tonemapping |
| `references/wgsl-porting-cheatsheet.md` | porting GLSL / Shadertoy code to valid Bevy WGSL |
| `references/library-index.md` | browsing all 136 WGSL helper functions across 15 `bevy_shader_coding::*` modules |
| `references/subject-routing.md` | starting from a visual subject ("mountains", "water", "clouds", "buildings") |
| `references/sdf-library-guide.md` | SDF exactness tiers (`@exact`/`@bound`/`@approx`), smooth blends, repetition, and deformation limits |
| `references/rendering-pipeline.md` | lighting rigs, shadows/AO, sky & fog, volumes, tonemapping, AA, and performance |
| `references/noise-use-cases.md` | choosing value/gradient/Voronoi/curl noise and fBm/ridged/billow/warp recipes |
| `references/procedural-buildings.md` | parcel IDs, massing, setbacks, facade filtering, and city repetition |
| `references/terrain-production.md` | heightfields, valleys, slope/altitude material blending, and terrain LOD |
| `references/water-quality.md` | ocean/coastal water, Gerstner waves, Fresnel, Beer-Lambert absorption, and foam |
| `references/vegetation-habitats.md` | placing tree groves, wet-bank species, and understory from shared fields |
| `references/forest-lod-temporal.md` | mesh/impostor LOD bands and temporal stability |
| `references/world-rendering.md` | large-scale world rendering, foliage detail, and underwater environments |
| `references/material-sampling.md` | breaking up tiled materials while preserving trim, layer masks, and relief |
| `references/frame-budgets.md` | diagnosing GPU frame time, culling, half-res passes, and benchmarking |
| `references/cinematic-shots.md` | framing motion, camera/light continuity, and shutter timing |
| `references/shader-workflow.md` | planning a complex shader end to end and visual review checklist |
| `references/composition-and-debugging.md` | diagnosing visual defects, framing, and lighting readability |
| `references/formula-cookbook.md` | multi-step mathematical recipes for lattices, terrain, and organic forms |
| `references/formula-code-couples-sdf.md` | equation-to-code couples for organic and modular SDFs |
| `references/formula-code-couples-terrain.md` | equation-to-code couples for heightfields, density fields, and atmosphere |
| `references/formula-code-couples-materials.md` | equation-to-code couples for masks, palettes, lighting terms, and motion |

## 5. Delivery

- Deliver clean Rust (`Material` / `Material2d` / pass wiring) and WGSL source, keeping artistic controls in a 16-byte-aligned uniform struct near the top.
- State whether the WGSL uses `#import bevy_shader_coding::*` (requiring module registration) or was bundled standalone via `wgsl_tools.py bundle`.
- Report lint and `naga` / `cargo check` validation results, any approximations or step-budget tradeoffs, and available `debug_mode` views.
