# ModelEngine compatibility sources

`26.3/entity.{vsh,fsh}` and `26.4/entity.{vsh,fsh}` are the unmodified vanilla
release shader baselines. They were retrieved from the corresponding release
tags in the [misode/mcmeta asset mirror](https://github.com/misode/mcmeta):

- `https://raw.githubusercontent.com/misode/mcmeta/26.3-assets/assets/minecraft/shaders/core/entity.vsh`
- `https://raw.githubusercontent.com/misode/mcmeta/26.3-assets/assets/minecraft/shaders/core/entity.fsh`
- `https://raw.githubusercontent.com/misode/mcmeta/26.4-assets/assets/minecraft/shaders/core/entity.vsh`
- `https://raw.githubusercontent.com/misode/mcmeta/26.4-assets/assets/minecraft/shaders/core/entity.fsh`

Run `python3 tools/generate_compatibility.py` to generate the new overlays.
The generator takes the existing player-part displacement, skin UV mapping,
and dithered alpha customization from `modelengine_26_2`, then applies them to
these baselines. Edit those inputs and regenerate when changing the port.
Locations 8 and 9 are reserved for the custom UV and part outputs; location 7
remains available to vanilla glint. Vulkan uses `gl_VertexIndex`, while OpenGL
uses `gl_VertexID`. The 26.3 and 26.4 fragment shaders retain their distinct
fog and OIT accumulation order. OIT alpha-only passes retain vanilla handling.

The release notes document the ShaderC/include/location changes in
[26.3](https://www.minecraft.net/en-us/article/minecraft-java-edition-26-3)
and the OIT/subpass changes in
[26.4](https://www.minecraft.net/en-us/article/minecraft-java-edition-26-4).

During this update, 286 vertex/fragment variants compiled successfully using
ShaderC from the local Minecraft LWJGL 3.4.1 library and the matching vanilla
include files. The checks covered Vulkan and OpenGL, alpha cutout, per-face and
non-cardinal lighting, emissive/overlay options, texture matrices, glint,
dissolve, and OIT accumulation/depth/transmittance variants. Native 26.4 subpass
variants were compiled for Vulkan only; Minecraft's conversion to OpenGL was
not exercised. This is a compilation check, not an in-game rendering check.
