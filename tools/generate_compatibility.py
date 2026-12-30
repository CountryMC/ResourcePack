"""Port the existing ModelEngine customization onto release-specific shaders."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONDITION = """#if defined(ALPHA_CUTOUT) && !defined(EMISSIVE) && !defined(NO_OVERLAY) && !defined(APPLY_TEXTURE_MATRIX)
#define MAYBE_PLAYERDISP 1
#endif
"""


def generate():
    legacy = ROOT / "modelengine_26_2/assets/minecraft/shaders/core"
    vertex = (legacy / "entity.vsh").read_text()
    fragment = (legacy / "entity.fsh").read_text()
    constants = vertex[vertex.index("#define SPACING"):vertex.index("void main()")]
    displacement = vertex[vertex.index("#ifdef MAYBE_PLAYERDISP", vertex.index("void main()")):]
    displacement = displacement.replace("gl_VertexID", "MODELENGINE_VERTEX_ID")
    fragment_constants = fragment[fragment.index("#define FADERANGE"):fragment.index("void main()")]
    fade = fragment[fragment.index("    #ifdef MAYBE_PLAYERDISP", fragment.index("void main()")):]
    fade = fade.rsplit("}", 1)[0].replace("fragColor", "color")
    fade = fade.replace("#ifdef MAYBE_PLAYERDISP", "#if defined(MAYBE_PLAYERDISP) && !defined(OIT_ALPHA_ONLY)")

    for version in ("26.3", "26.4"):
        source = ROOT / "design/compatibility" / version
        output = ROOT / f"modelengine_{version.replace('.', '_')}/assets/minecraft/shaders/core"
        output.mkdir(parents=True, exist_ok=True)
        vsh = (source / "entity.vsh").read_text()
        declarations = CONDITION + """
#define SPLITMODEL 0
#ifdef VULKAN
#define MODELENGINE_VERTEX_ID gl_VertexIndex
#else
#define MODELENGINE_VERTEX_ID gl_VertexID
#endif
#ifdef MAYBE_PLAYERDISP
uniform sampler2D Sampler0;
layout(location = 8) out vec2 texCoord1;
layout(location = 9) out float part;
""" + constants
        vsh = vsh.replace("void main() {", declarations + "\nvoid main() {")
        vsh = vsh.rsplit("}", 1)[0] + displacement
        (output / "entity.vsh").write_text(vsh)

        fsh = (source / "entity.fsh").read_text()
        declarations = CONDITION + """
#ifdef MAYBE_PLAYERDISP
layout(location = 8) in vec2 texCoord1;
layout(location = 9) in float part;
""" + fragment_constants
        fsh = fsh.replace("vec4 calculateFinalColor", declarations + "\nvec4 calculateFinalColor")
        # Fade before OIT premultiplication; retain each release's fog order.
        fsh = fsh.replace("    #ifdef OIT_ACCUMULATE\n", fade + "\n    #ifdef OIT_ACCUMULATE\n", 1)
        (output / "entity.fsh").write_text(fsh)
        print(f"Generated ModelEngine overlay for {version}")


if __name__ == "__main__":
    generate()
