#!/usr/bin/env python3
"""Confere se os dois destinos do NutriCore estão na MESMA versão.

Vai em cada repositório publicado como .github/conferir_versao.py e roda no GitHub
(workflow conferir-versao.yml) a cada push e uma vez por dia. Também roda à mão:
  python3 .github/conferir_versao.py

Reprova (código de saída 1) quando:
  - o index.html deste repositório não bate com o hash do VERSAO.json deste repositório
    (alguém editou o arquivo sem passar pelo publicar.py);
  - o VERSAO.json do outro repositório é diferente deste (um destino foi atualizado e o
    outro não);
  - o index.html do outro repositório não bate com o hash do VERSAO.json.
Só usa a biblioteca padrão do Python.
"""
import hashlib, json, os, sys, urllib.request

REPOS = {
    'adrianofabri/nutricore': 'index.html',
    'adrianofabri/adrianofabri.github.io': 'prescricao-metabolica/index.html',
}
RAW = 'https://raw.githubusercontent.com/%s/main/%s'


def baixar(repo, caminho):
    req = urllib.request.Request(RAW % (repo, caminho), headers={'User-Agent': 'conferir-versao', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    este = os.environ.get('GITHUB_REPOSITORY') or (
        'adrianofabri/adrianofabri.github.io' if os.path.isdir(os.path.join(raiz, 'prescricao-metabolica'))
        else 'adrianofabri/nutricore')
    if este not in REPOS:
        sys.exit('Repositório desconhecido: %r' % este)
    outro = next(r for r in REPOS if r != este)
    erros = []
    man = json.load(open(os.path.join(raiz, 'VERSAO.json'), encoding='utf-8'))
    chave = '%s:%s' % (este, REPOS[este])
    h = hashlib.sha256(open(os.path.join(raiz, REPOS[este]), 'rb').read()).hexdigest()
    if man['arquivos'].get(chave) != h:
        erros.append('%s não bate com o VERSAO.json deste repositório (editado fora do publicar.py?)' % REPOS[este])
    try:
        man_outro = json.loads(baixar(outro, 'VERSAO.json'))
    except Exception as e:  # noqa: BLE001
        man_outro = None
        erros.append('não consegui ler o VERSAO.json de %s: %s' % (outro, e))
    if man_outro is not None:
        if man_outro != man:
            erros.append('DESTINOS DIFERENTES: este repositório está na versão %s e %s está na versão %s'
                         % (man.get('versao'), outro, man_outro.get('versao')))
        else:
            h2 = hashlib.sha256(baixar(outro, REPOS[outro])).hexdigest()
            if man['arquivos'].get('%s:%s' % (outro, REPOS[outro])) != h2:
                erros.append('%s:%s não bate com o VERSAO.json' % (outro, REPOS[outro]))
    if erros:
        print('REPROVADO\n  - ' + '\n  - '.join(erros))
        sys.exit(1)
    print('OK: os dois destinos estão na versão %s e os arquivos batem com o VERSAO.json.' % man['versao'])


if __name__ == '__main__':
    main()
