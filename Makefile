.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara253 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara253 demo

grafico:
	./bin/ara253 grafico assets/grafico.svg

serve:
	./bin/ara253 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara253 grafico /tmp/grafico-253.svg
	diff assets/grafico.svg /tmp/grafico-253.svg
	./bin/ara253 demo > /dev/null
	./bin/ara253 analisar exemplo/listas.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
