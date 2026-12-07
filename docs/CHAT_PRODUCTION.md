# Produção cinematográfica pelo ChatGPT

Objetivo principal: usar este repositório como biblioteca de referência e código reutilizável para produzir episódios dentro do chat, sem instalação ou renderização obrigatória no computador da proprietária.

## Fluxo
1. Consultar a branch main e identificar o motor e dependências disponíveis.
2. Receber roteiro e narração na conversa.
3. Preparar um manifesto de planos, câmeras, trajetórias e animações.
4. Executar no ambiente disponível do chat. Priorizar OpenGL/GLSL via contexto headless quando disponível; Blender é backend opcional, não requisito para a usuária.
5. Priorizar geometria animada real, evitando substituir animação por imagens estáticas sem informar.
6. Compor narração, trilha e legendas curtas, legíveis, sincronizadas; verificar duração, resolução, codec, áudio e amostras de quadros antes de entregar MP4.
7. Registrar melhorias reutilizáveis no repositório.

## Privacidade e limites
O repositório é público na data desta definição. Publicar apenas infraestrutura autorizada; manter episódios inéditos, narrações, logo e assets exclusivos fora do Git público. Não presumir que arquivos temporários persistem entre chats. GitHub guarda código e referências, não fornece automaticamente GPU ou execução. Conferir disponibilidade de dependências, acesso a assets e orçamento de renderização em cada sessão. Não afirmar renderização concluída sem verificar o arquivo. Se houver limitações, entregar resultados verificáveis e informar o que faltou.

## Padrão de direção
Formato vertical 9:16, movimento real de objetos e câmeras, materiais fisicamente inspirados, iluminação atmosférica, animações contínuas, legendas em branco e dourado, narração integral, trilha discreta. Preferir 1080x1920 nativo e 24 FPS reais quando viável. Identificar reconstruções ilustrativas de acontecimentos reais.
