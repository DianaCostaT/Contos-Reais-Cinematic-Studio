# Contos Reais Cinematic Studio

Infraestrutura pública de produção audiovisual 3D. Assets, episódios inéditos, narrações e credenciais permanecem locais. Não há licença de redistribuição concedida para o código próprio.

## Instalação (Windows)
Instale Blender 4.x e FFmpeg. Use Python 3.11+.

```powershell
python studio.py init
python studio.py demo
python studio.py render private/demo.json --blender "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
```

Ajuste o caminho do Blender à instalação real. O demo cria uma cena procedural de voo, não um episódio factual. O render utiliza o Blender em modo headless e exporta MP4 H.264. A GPU é selecionada pelo Blender; EEVEE depende dos drivers disponíveis.

## Estado
Base V5 experimental: manifesto de cenas, trajetórias interpoladas, importação GLB/glTF/OBJ/FBX, render EEVEE, montagem FFmpeg. Editor visual, rigging automático, PBR avançado e alinhamento por palavra ainda não implementados.
