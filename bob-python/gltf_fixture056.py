"""Synthetic glTF descriptor testing local metadata, not a renderable mesh."""
import json
DOC={"asset":{"version":"2.0"},"buffers":[{"uri":"good.bin","byteLength":4},{"uri":"short.bin","byteLength":5}],"images":[{"uri":"absent.png"},{"uri":"ok%20tex.png"},{"uri":"data:image/png;base64,abc"},{"bufferView":0},{"uri":"https://example.com/image.png"},{"uri":"../outside.png"}]}
FILES={"model.gltf":json.dumps(DOC,separators=(",",":")).encode(),"good.bin":b"1234","short.bin":b"12","ok tex.png":b"synthetic"}
