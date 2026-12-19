# Bevy Shader Skills (Rust + WGSL)

A native **Bevy (Rust 0.15/0.16+) + WGSL** coding-agent skill for writing, porting, debugging, and optimizing procedural shaders — including a `naga`-validated WGSL helper library, Bevy starter templates, graphics math references, and a Python 3 bundler/linter CLI.

> **Credit & Attribution:** This repository is a Bevy + WGSL adaptation inspired by and adapted from **[gokayfem/shader-skills](https://github.com/gokayfem/shader-skills)** (originally built for GLSL ES 3.00 / Shadertoy / WebGL2). All graphics math references and helper library concepts are adapted from that project with gratitude under the MIT License.

---

## What's Included

```
skills/bevy-shader-coding/
├── SKILL.md                     # Agent skill instructions (Bevy 0.15/0.16+ & WGSL conventions)
├── wgsl/                        # 15 naga-validated WGSL modules (136 documented functions)
│   ├── common.wgsl              # Constants, Euclidean mod_f32/v2/v3, rot2, shaping curves
│   ├── hash.wgsl                # Bit-exact PCG integer hashes (hash11..hash44; no sin hashes)
│   ├── noise.wgsl               # Value, gradient (with analytic derivs), fBm, ridged, billow, warp, curl, Voronoi
│   ├── pattern.wgsl             # Box-filtered checker/grid/stripes, hex grids, bricks, Truchet arcs
│   ├── sdf2d.wgsl               # 11 exact 2D SDF primitives
│   ├── sdf3d.wgsl               # 15 3D SDF primitives (@exact / @bound)
│   ├── operators.wgsl           # Boolean CSG, smooth blends, material-preserving min, onion, extrude, revolve
│   ├── domain.wgsl              # Infinite/limited/polar repetition, mirror, twist, bend
│   ├── raymarch.wgsl            # Analytic ray-sphere/plane/box, sphere tracing, tetrahedral normals, soft shadow, AO
│   ├── camera.wgsl              # Bevy Y-down UV -> +Y-up conversion, look-at basis, pinhole rays
│   ├── lighting.wgsl            # Cook-Torrance GGX PBR, Schlick Fresnel, wrap diffuse, hemisphere, translucency, rim
│   ├── color.wgsl               # Linear/sRGB, IQ cosine palettes, HSV, AgX & ACES tonemapping, TPDF dither
│   ├── atmosphere.wgsl          # Rayleigh/Mie phase, sky gradient, exponential & height fog
│   ├── water.wgsl               # Gerstner waves, Beer-Lambert absorption, water Fresnel, foam masks
│   └── debug.wgsl               # SDF iso-contours, normal RGB, golden-ratio IDs, step-count heatmaps
├── templates/                   # Idiomatic Bevy Rust + WGSL starters (16-byte aligned uniforms)
│   ├── material_2d/             # Custom Material2d (2D SDF + anti-aliasing)
│   ├── material_3d/             # Custom 3D Material (world-space fBm + linear HDR PBR)
│   └── fullscreen_raymarch/     # Fullscreen procedural raymarching canvas (Bevy equivalent of Shadertoy)
├── references/                  # 22 guides: Bevy integration, WGSL porting cheatsheet, library index + 19 graphics math guides
└── scripts/
    └── wgsl_tools.py            # Python 3 stdlib CLI: list, search, bundle, check (+ naga), index
```

---

## Key Differences from Original GLSL / Shadertoy Skill

| Area | Original (`gokayfem/shader-skills`) | This Repo (`bevy-shader-skills`) |
|---|---|---|
| **Language & Runtime** | GLSL ES 3.00 / Shadertoy (`mainImage`) / WebGL2 | **WGSL** / **Bevy (Rust 0.15/0.16+)** / `wgpu` & `naga` |
| **Module System** | Custom GLSL dependency inliner | Bevy `naga_oil` `#define_import_path` & `#import bevy_shader_coding::*` + standalone bundler |
| **Uniforms & Time** | `iTime`, `iResolution`, `iFrame` | `bevy_pbr`/`bevy_sprite` `globals.time`, `view.world_position`, 16-byte aligned `AsBindGroup`/`ShaderType` |
| **Color Pipeline** | Manual tonemap + `linearToSrgb` in fragment shader | **Linear HDR output** by default (lets Bevy's Camera `Tonemapping` & bloom work without double-tonemapping) |
| **Coordinates** | Bottom-left `fragCoord` (+Y up) | Bevy top-left UVs (+Y down) with `uv_bevy_y_up()` helper + right-handed +Y up 3D world |
| **WGSL Strictness** | GLSL overloading, `mod()`, `? :`, mutable params | Distinct typed names, Euclidean `mod_f32/v2/v3`, `select(f, t, c)`, immutable params, uniform control flow |
| **Validation** | `glsl_tools.py` + `glslangValidator` | `wgsl_tools.py` (GLSL-leftover linter, alignment hints, bundler) + **`naga` CLI** compiler validation |

---

## Installing & Using with Coding Agents

### Claude Code / Codex / Cursor

Copy or symlink `skills/bevy-shader-coding` into your project's or user's skills directory:

- **Claude Code (project)**: `.claude/skills/bevy-shader-coding/`
- **Codex / Agent Skills standard**: `.agents/skills/bevy-shader-coding/`
- **Cursor**: reference `skills/bevy-shader-coding/SKILL.md` from `.cursor/rules/`

Or clone this repo alongside your Bevy project and point your agent to `skills/bevy-shader-coding/SKILL.md`.

### Using the CLI Tool (`wgsl_tools.py`)

Requires only **Python 3** (standard library). Install `naga-cli` (`cargo install naga-cli`) for full WGSL compiler validation.

```bash
cd skills/bevy-shader-coding

# List all 15 modules and 136 WGSL functions
python3 scripts/wgsl_tools.py list

# Search functions and references
python3 scripts/wgsl_tools.py search voronoi
python3 scripts/wgsl_tools.py search water fresnel

# Bundle a shader that uses #import bevy_shader_coding::* into a single standalone Bevy asset
python3 scripts/wgsl_tools.py bundle templates/fullscreen_raymarch/fullscreen_raymarch.wgsl -o out.wgsl

# Lint all library modules and templates (and validate with naga if installed)
python3 scripts/wgsl_tools.py check --require-naga

# Verify references/library-index.md is up to date
python3 scripts/wgsl_tools.py index --check
```

---

## License

MIT License — see [LICENSE](LICENSE). Includes attribution to the original [gokayfem/shader-skills](https://github.com/gokayfem/shader-skills) repository.
