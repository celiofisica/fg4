# App de Física Geral IV (Física Moderna)

App em Streamlit para os alunos: em cada semana aparecem o resumo do capítulo
da apostila, as fórmulas principais, os vídeos da VAV e da DALET e os links
de entrega de cada atividade, com o aviso de que a tarefa vale só se estiver
escrita à mão e escaneada em PDF.

## Arquivos

| Arquivo | Para que serve |
|---|---|
| `app.py` | O app. Não precisa mexer. |
| `semanas.yaml` | **Todo o conteúdo**: datas, links de entrega, resumos, vídeos e o texto "Como entregar". É o único arquivo que você edita. |
| `requirements.txt` | Bibliotecas que o Streamlit Cloud instala. |

## O que preencher em `semanas.yaml`

1. `disciplina` → `periodo`, `professor`, `inicio_semestre` (a segunda-feira
   da semana 1; com ela o app abre sozinho na semana atual) e `link_apostila`.
2. Links de entrega:
   - um formulário para o semestre todo: cole em `link_entrega_padrao` (`vav` e `dalet`);
   - um formulário por semana: cole em `entrega: vav:` e `entrega: dalet:` de cada semana.
   O link da semana tem prioridade sobre o padrão. Enquanto estiver vazio, o
   aluno vê "O link de entrega ainda não foi publicado".
3. `data_entrega` de cada semana e `data_prova` das semanas 9 e 18, no formato `"15/03/2027"`.

Depois de editar, confira o recuo (só espaços, nunca TAB). Se algo quebrar, o
app mostra um aviso com a linha do erro em vez de cair.

## Publicar no Streamlit Community Cloud (grátis)

1. **Crie um repositório no GitHub** (ex.: `fg4-app`). Em *Add file → Upload
   files*, envie `app.py`, `semanas.yaml`, `requirements.txt` e este `README.md`,
   e clique em *Commit changes*.
2. Entre em **https://share.streamlit.io** com a sua conta do GitHub.
3. Clique em **Create app → Deploy a public app from GitHub** (o nome do botão
   pode variar um pouco).
4. Escolha o repositório, a branch `main` e o arquivo `app.py`. Em *App URL*
   dá para escolher um endereço fácil, como `fg4-ifes.streamlit.app`.
   Em *Advanced settings*, escolha Python 3.12.
5. Clique em **Deploy**. Em um ou dois minutos o app está no ar. Esse é o link
   para passar aos alunos.

### Atualizar durante o semestre

No GitHub, abra `semanas.yaml`, clique no lápis (*Edit*), altere e faça
*Commit changes*. O app se atualiza sozinho.

### Link direto para uma semana

Acrescente `?semana=N` ao endereço, por exemplo
`https://fg4-ifes.streamlit.app/?semana=5`. Bom para mandar no grupo da turma.

### Observações

- Apps gratuitos "dormem" depois de alguns dias sem acesso; o primeiro aluno
  que abrir clica em *Wake up* e espera uns segundos.
- O app é público: qualquer pessoa com o link vê o conteúdo e os links de entrega.

## Rodar no seu computador (opcional)

```bash
pip install -r requirements.txt
streamlit run app.py
```
