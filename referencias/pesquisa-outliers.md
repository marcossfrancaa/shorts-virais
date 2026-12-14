# Pesquisa de outliers (pra qualquer nicho)

**Outlier** = vídeo com views muito acima do tamanho do canal (5x os inscritos ou mais). Ele prova que a ESTRUTURA funcionou, não o canal grande.

## Antes de tudo: o que está em alta agora (todo vídeo)
O tema do vídeo sai do que está subindo no nicho, não de palpite.
- **Com vidIQ conectado:** pesquisa de palavras-chave do nicho (volume, concorrência, se está subindo) e vídeos em alta/outliers do nicho dos últimos dias.
- **Sem vidIQ:** autocompletar da busca do YouTube e do TikTok, filtro Shorts + "esta semana" ordenado por visualizações, `python tools/seo.py "termo"` e uma busca na web pelo assunto do momento no nicho.
- Anote 3 a 5 palavras ou assuntos em alta, escolha o tema que junta uma delas com uma estrutura vencedora (abaixo) e registre no `historico-<canal>.md` de onde veio.

## Onde procurar
- **EUA primeiro** (a tendência chega lá antes): termos em inglês do nicho + "shorts". Ex.: oração = "prayer", "pray before", "God told me", "what if you prayed"; finanças = "what if you saved"; curiosidades = "what happens if".
- **Brasil** depois: os mesmos temas em português, pra ver o que já chegou e o que ainda não tem.
- YouTube (filtro Shorts, últimos 3 meses, ordenar por visualizações), TikTok (busca + aba Vídeos) e Instagram Reels.
- Com `YOUTUBE_API_KEY`: `python tools/outliers.py "termo" --pais US --idioma en` e depois `--pais BR --idioma pt`.

## O que anotar de cada outlier (só estrutura)
| campo | exemplo |
|---|---|
| gancho 0-2 s | pergunta "E se...?" com a situação já na tela |
| promessa | o que vai acontecer se a pessoa continuar assistindo |
| formato | qual de `formatos.md` (desafio de dias, E se, lista, história...) |
| partes | como divide (dias, níveis, itens, antes/depois); contagem só se o vencedor usa |
| complicação | o que tenta atrapalhar em cada marco |
| virada | o resultado inesperado (cortes rápidos) |
| segunda virada | o detalhe que faz rever ("Pera... o quê?") |
| final | volta pro começo (loop) |
| CTA | uma palavra no comentário |
| duração e ritmo | duração do viral (a nossa é 20 a 40 s por padrão; só passe disso se os vencedores do tema forem longos), quantos cortes em 10 s |

Depois escolha a estrutura que mais se repete entre os vencedores e escreva uma situação NOVA nela. Nunca copie texto, desenho, personagem ou música.
