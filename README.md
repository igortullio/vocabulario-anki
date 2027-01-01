# Vocabulário – baralho do Anki

Um baralho do [Anki](https://apps.ankiweb.net/) com palavras incomuns do
português que aparecem nos livros que eu leio, no mesmo estilo de
[Ultimate Geography](https://github.com/anki-geo/ultimate-geography).

Os cards ensinam a palavra em **contexto geral**, e não só no sentido em que
ela apareceu no livro.

## Cards

Cada palavra é uma nota com um card:

| Frente | Verso |
| --- | --- |
| palavra | foto (só nas palavras concretas), significado e frase de exemplo do dia a dia |

A palavra é lida em voz alta (português do Brasil) pelo leitor de texto do
próprio Anki, com as vozes do sistema: não há arquivos de áudio no baralho.
Se não ouvir nada, instale uma voz em português nas configurações do
aparelho (no iPhone/Mac: Acessibilidade → Conteúdo Falado → Vozes).

Os cards novos aparecem em ordem aleatória (a mesma em todo build, então
atualizar o baralho não embaralha de novo).

## Download

Baixe o `Vocabulario.apkg` da [última release](../../releases/latest), ou dos
artefatos da última execução do workflow *Build decks*, e abra no Anki.

Atualizar é seguro: as notas têm IDs estáveis, então importar uma versão nova
atualiza os cards existentes e mantém o histórico de revisões.

## Tags

As tags guardam de onde a palavra veio, para criar baralhos filtrados:

- `Livro::Os_Três_Mosqueteiros`, `Livro::Taticamente`
- `Livro::Os_Três_Mosqueteiros::Cap::59` – capítulo em que a palavra apareceu
  (uma palavra pode ter vários)

Exemplo: `tag:Livro::Os_Três_Mosqueteiros::Cap::5*` pega os capítulos 50 a 59.

## Estrutura

```
src/data/words.csv     uma linha por palavra
src/data/photos.csv    palavras concretas e o artigo da Wikipédia de onde vem a foto
src/data/credits.csv   autor e licença de cada foto (gerado)
src/media/             fotos (Wikimedia Commons)
src/templates/         frente, verso e CSS dos cards
scripts/build.py       gera build/Vocabulario.apkg
scripts/fetch_photos.py baixa as fotos da Wikipédia/Commons
```

### Colunas de `words.csv`

| coluna | conteúdo |
| --- | --- |
| `palavra` | a palavra ou expressão (precisa ser única: é o ID da nota) |
| `significado` | definição em contexto geral |
| `exemplo` | frase de uso fora do livro |
| `dica` | etimologia, sinônimos, confusões comuns (opcional; fica guardada na nota, mas não aparece no card) |
| `imagem` | nome do arquivo em `src/media` (opcional) |
| `livro` | livro em que a palavra apareceu |
| `capitulos` | capítulos, separados por `;` |

## Adicionando palavras

Acrescente uma linha em `src/data/words.csv`, ou várias de uma vez com
`python scripts/add_words.py novas.json` (ele não repete palavras). Para gerar o
arquivo do Anki à mão:

```bash
pip install -r requirements.txt
python scripts/build.py
```

Não mude o texto da coluna `palavra` de uma linha que já existe: ela é o ID da
nota, e mudá-la cria um card novo (perdendo o histórico).

## Sincronização automática com o Anki (Mac)

O Mac procura palavras novas neste repositório a cada 15 minutos e as manda para
o Anki, sem baixar nem importar arquivo:

1. No Anki, em *Ferramentas → Complementos → Instalar complementos*, use o código
   `2055492159` (AnkiConnect) e reinicie o Anki.
2. Na pasta do repositório, rode `./scripts/install_mac.sh`.

Com o Anki fechado nada acontece, e a próxima tentativa envia o que faltou. Os
cards novos vão para o baralho em que os outros já estão, com qualquer nome, e o
progresso das revisões é mantido. O texto do repositório vale mais que o do Anki:
edições feitas direto no Anki são substituídas.

- Rodar na hora: `.venv/bin/python scripts/sync_anki.py --force`
- Registro: `~/Library/Logs/anki-portuguese-vocabulary.log`
- Desligar: `./scripts/install_mac.sh --remove`

Não use um runner self-hosted do GitHub Actions para isso enquanto o repositório
for público: um pull request de outra pessoa poderia rodar código no seu Mac.

## Fotos

Palavras concretas (cimitarra, estribo, campanário…) podem ter foto; as outras
ficam sem imagem. Liste a palavra e o artigo da Wikipédia em inglês em
`src/data/photos.csv` e rode o workflow **Fetch photos** (aba *Actions* →
*Run workflow*) ou, localmente, `python scripts/fetch_photos.py`. O autor e a
licença de cada foto ficam em `src/data/credits.csv` e no campo Crédito da nota,
fora do card.
Revise as fotos baixadas: quando uma não servir, apague o arquivo, esvazie a
coluna `imagem` e ponha `-` na coluna `foto` de `photos.csv`.

## Créditos

Fotos: Wikimedia Commons, cada uma com autor e licença em `src/data/credits.csv`.
