"""Desactiva el audio focus de Levyra (para que Vera hable sin ducking).

ExoPlayer pide audio focus cuando setAudioAttributes(..., true). Con false deja
de pedirlo: no se agacha ni se pausa cuando otra app (Vera) reproduce audio.
"""
import pathlib
import sys

raiz = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "levyra")
cambios = 0


def parchear(rel, viejo, nuevo):
    global cambios
    ruta = raiz / rel
    texto = ruta.read_text(encoding="utf-8")
    if viejo not in texto:
        print("NO ENCONTRADO en", rel)
        return
    ruta.write_text(texto.replace(viejo, nuevo), encoding="utf-8")
    cambios += 1
    print("parcheado:", rel)


parchear(
    "app/src/main/java/com/luc4n3x/levyra/player/PlaybackService.kt",
    "                    .build(),\n                true\n            )",
    "                    .build(),\n                false\n            )",
)
parchear(
    "app/src/main/java/com/luc4n3x/levyra/player/PlaybackService.kt",
    "player.setAudioAttributes(restore, true)",
    "player.setAudioAttributes(restore, false)",
)
parchear(
    "app/src/main/java/com/luc4n3x/levyra/feature/discovery/DiscoveryPreviewPlayer.kt",
    "                true\n            )",
    "                false\n            )",
)

# AUTOPLAY de links compartidos: Levyra abre un dialogo con "Play"; con
# levyra.autoplay=true se reproduce solo (lo manda Vera).
modelo = raiz / "app/src/main/java/com/luc4n3x/levyra/feature/sharedmedia/SharedMediaModels.kt"
texto = modelo.read_text(encoding="utf-8")
viejo = "    val bulkUnrecognized: Int = 0\n)"
nuevo = "    val bulkUnrecognized: Int = 0,\n    val autoPlay: Boolean = false\n)"
assert viejo in texto, "modelo SharedMediaRequest no encontrado"
modelo.write_text(texto.replace(viejo, nuevo, 1), encoding="utf-8")
cambios += 1

launch = raiz / "app/src/main/java/com/luc4n3x/levyra/LevyraLaunchActions.kt"
texto = launch.read_text(encoding="utf-8")
viejo = "                pendingSharedMedia.value = request"
nuevo = ("                pendingSharedMedia.value = request.copy(\n"
         "                    autoPlay = intent.getBooleanExtra(\"levyra.autoplay\", false)\n"
         "                )")
assert viejo in texto, "LevyraLaunchActions no encontrado"
launch.write_text(texto.replace(viejo, nuevo, 1), encoding="utf-8")
cambios += 1

vm = raiz / "app/src/main/java/com/luc4n3x/levyra/viewmodel/LevyraViewModel.kt"
texto = vm.read_text(encoding="utf-8")
viejo = ("            result.onSuccess { preview ->\n"
         "                _state.update { it.copy(sharedMediaPreview = preview) }\n"
         "            }.onFailure { error ->")
nuevo = ("            result.onSuccess { preview ->\n"
         "                _state.update { it.copy(sharedMediaPreview = preview) }\n"
         "                if (preview.request.autoPlay && preview.tracks.isNotEmpty()) {\n"
         "                    playSharedMedia()\n"
         "                }\n"
         "            }.onFailure { error ->")
assert viejo in texto, "LevyraViewModel onSuccess no encontrado"
vm.write_text(texto.replace(viejo, nuevo, 1), encoding="utf-8")
cambios += 1

# Se deja compileSdk/targetSdk como vienen (37): las dependencias lo piden.

if cambios < 3:
    raise SystemExit("no se aplicaron todos los parches (%d)" % cambios)
print("listo: %d parches" % cambios)
