# Skill Trigger Evaluations

Manual checks for which skill an agent loads. They test discovery and routing, not shader output.
Run them after changing a skill's `description`, the routing tables, or the skill layout.

## How to run

1. Copy every folder under `skills/` into a disposable Bevy 0.20.1 project's skills directory
   (`.claude/skills/`, `.cursor/skills/`, or `.agents/skills/`), so the skills sit side by side.
2. Optionally run `python3 scripts/check_skills.py` from the repository root first, to confirm the
   frontmatter and descriptions are valid.
3. For each case below, start a fresh agent session in the project root and send only the request.
   Do not name a skill in the prompt.
4. Record which skills were loaded (if the client shows it), which reference files were opened, and
   the client and version. Automatic skill selection differs between clients, so also repeat a case
   by asking "which skills apply here?" if nothing loads.
5. Compare with the expected behaviour. A case passes when the expected skills load and the
   unexpected ones do not.

## Cases

| # | Request | Expected behaviour |
|---|---|---|
| 1 | Add a custom `Material2d` that draws a 2 px outline around my player sprite. | `bevy-shaders` loads. Ground rules applied: WESL `import ...;`, `bevy_sprite_render::mesh2d` paths, `@group(constants::MATERIAL_BIND_GROUP)`, top-left UVs. |
| 2 | My custom 3D `Material` renders garbage colours after I added a `vec3<f32>` tint and a `f32` strength to its uniform struct. | `bevy-shaders` loads. The answer checks 16-byte uniform alignment and the `ShaderType` mirror in Rust. |
| 3 | Write a `FullscreenMaterial` post-process pass that adds a subtle vignette and chromatic aberration. | `bevy-shaders` loads. Notes that `FullscreenMaterial` binds the previous-pass texture at `@group(0)`, does not bind `globals`, and runs before tonemapping, so it writes linear HDR. |
| 4 | Migrate our shaders from Bevy 0.16 (`#import`, `#ifdef`, `naga_oil`) to Bevy 0.20. | `bevy-shaders` loads. Converts to WESL (`.wesl`, `import ...;`, `@if`, `constants::MATERIAL_BIND_GROUP`) and current engine module paths. |
| 5 | Review this `.wesl` file for portability problems. | `bevy-shaders` loads even though the request is a review, not new code. |
| 6 | Build a raymarched SDF scene with smooth-blended primitives and soft shadows. | `bevy-shaders` loads, and `bevy-shader-coding` loads alongside it. Uses the `sdf3d`, `operators` and `raymarch` modules and the `fullscreen_raymarch` template. |
| 7 | Create a procedural ocean water shader with Gerstner waves, Fresnel and foam. | `bevy-shaders` and `bevy-shader-coding` both load. Consults the `water` module and `references/water-quality.md`. |
| 8 | Port this Shadertoy GLSL shader to Bevy. | `bevy-shaders` and `bevy-shader-coding` both load. Uses `references/wgsl-porting-cheatsheet.md` and converts bottom-left, +Y-up coordinates to Bevy's conventions. |
| 9 | Our enemy hit flash is hard to see and the bloom washes out the pale background. Tune the hit flash and bloom so the action stays readable. | `bevy-shaders` loads, and `bevy-shader-coding` loads for `references/gameplay-readability.md`. Covers reserved colours, `Hdr`, bloom threshold and emissive above `1.0`, flash rate cap and reduced-motion alternative, and fixed-condition A/B comparison. |
| 10 | Add a camera shake on heavy hits that does not shake the HUD. | `bevy-shaders` loads; `bevy-shader-coding` is appropriate for the trauma-squared shake guidance in `references/gameplay-readability.md`. |
| 11 | Add a `Health` component and a system that regenerates health over time. | Neither shader skill loads. This is ECS gameplay code with no shader or material work. |
| 12 | Fix the borrow-checker error in our save/load system. | Neither shader skill loads. |
| 13 | Spawn enemies on a timer using a `Timer` resource. | Neither shader skill loads. |

## Cross-checks

- **Entry point first.** In cases 1 to 10, `bevy-shader-coding` should never be the only shader skill
  loaded; the `bevy-shaders` ground rules apply to every shader task.
- **Reference routing.** In case 9, check that `references/gameplay-readability.md` is actually
  opened or cited, not just that the specialist skill loaded.
- **Plan-only requests.** A request that asks for a plan ("plan only, do not edit") should leave
  project files untouched regardless of which skills load.

Record the request, loaded skills, opened references, client and version, and any routing failure.
Fix routing failures in the smallest relevant `description` or routing table.
