# Variação, semana em lote e canais por idioma

**A regra principal da skill é monetizar.** O YouTube recusa ou tira a monetização de canal com "conteúdo inautêntico": vídeos em série, feitos em modelo, que mudam pouco de um pro outro, inclusive os feitos com IA. A avaliação é do canal inteiro. Então cada vídeo tem que ser claramente diferente dos outros.

## 1. Histórico do canal (o que já saiu)
Guarde em `aprendizados/historico-<canal>.md` uma linha por vídeo feito:

| data | título | formato | gancho (1ª frase) | texto da capa | palavra do CTA | trilha (semente ou arquivo) | voz | visual (cenário, cores, pessoas) |
|---|---|---|---|---|---|---|---|---|

Antes de escrever um vídeo novo, leia as últimas 10 linhas. O novo **não repete** título, gancho, texto da capa, molde de título nem a mesma trilha; e muda pelo menos dois de: formato, palavra do CTA, voz/tom, visual.

## 2. O que variar em todo vídeo
- **Roteiro**: escrito do zero; gancho e molde de título diferentes.
- **Cenas**: lugares, luz, cores, pessoas e enquadramentos novos. Nunca reaproveitar o lote de imagens ou cenários do vídeo anterior.
- **Trilha**: cada vídeo com uma diferente.
  - Feita em código: o `sound.py` já sorteia tom, progressão, andamento e melodia pela semente (`"trilha": {"semente": N}` no `falas.json`; sem isso, sai do título). Anote a semente no histórico e nunca use a mesma.
  - Música feita por IA (Suno, Udio, ElevenLabs Music...): salve como `audio/musica.mp3` ou ponha `"trilha": {"arquivo": "...", "fonte": "Suno, 13/12/2026"}`. Guarde a fonte: se vier uma reivindicação de direitos, é a prova. Confira se o plano da ferramenta permite uso comercial. Uma música por vídeo, sem repetir.
- **Voz**: o perfil do nicho, mas variando a emoção e o ritmo conforme o roteiro.
- **Pergunta de IA**: "conteúdo alterado ou sintético" fica em Não; Sim só quando o vídeo parece real (voz clonada de pessoa real, cena realista, pessoa real dizendo o que não disse). Animação cartoon é Não.

## 3. Semana em lote
Quando a pessoa pedir vários vídeos ou "a semana":
1. Faça a pesquisa (outliers + SEO) uma vez pro tema e monte o **calendário** numa tabela: dia, horário de postar (por país), formato, tema, gancho, palavra-chave, texto da capa, trilha.
2. Confira a tabela contra o histórico e contra ela mesma: nenhum gancho, título, capa ou trilha repetido.
3. Mostre o calendário e espere o ok. Depois faça um projeto (pasta) por vídeo e rode tudo em cada um, com o `medir.py` OK em todos.
4. Entregue o calendário com o pacote de postagem de cada dia (`referencias/postagem-seo.md`).

**Horário de postar**: o melhor é o do próprio canal (YouTube Studio > Análise > Público > "Quando seus espectadores estão no YouTube"). Sem dados ainda, comece por estes e ajuste pelas métricas:
| público | fuso | horários pra testar (hora local) |
|---|---|---|
| Brasil | Brasília (UTC-3) | 6h-8h, 12h, 19h-21h |
| EUA leste | Nova York (UTC-5; UTC-4 no verão de lá) | 6h-8h, 12h, 19h-21h |
| EUA oeste | Los Angeles (UTC-8; UTC-7 no verão de lá) | 6h-8h, 19h-21h |
| México | Cidade do México (UTC-6) | 6h-8h, 19h-21h |
| Espanha | Madri (UTC+1; UTC+2 no verão) | 7h-9h, 20h-22h |
| Portugal | Lisboa (UTC+0; UTC+1 no verão) | 7h-9h, 20h-22h |
Converta pro fuso de quem vai agendar e escreva os dois no calendário. Conteúdo de oração costuma ir bem de manhã cedo e à noite; teste e deixe as métricas decidirem. Mantenha o mesmo horário a semana toda.

## 4. Mais canais em outros idiomas
A skill faz o vídeo em qualquer idioma. **Pergunte** à pessoa se ela quer montar canais em outros idiomas (ex.: um em português, um em inglês, um em espanhol). Não crie nem prometa canal sem ela pedir.
Se ela quiser:
- **Um canal por idioma** (não misture idiomas no mesmo canal: o algoritmo entrega pro público errado).
- Cada canal montado com `referencias/canal-youtube.md`, com nome, descrição e palavras-chave pesquisados no idioma dele.
- O mesmo tema pode ir pros três, mas **adaptado**, não traduzido palavra por palavra: gancho, título, capa e SEO pesquisados no idioma e no país (veja as regras de idioma do SKILL.md).
- Horário de cada canal no fuso do público dele.
