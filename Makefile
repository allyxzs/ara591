.PHONY: build test demo grafico serve assets check clean

build:
	python3 -m compileall -q src

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara591 demo

grafico:
	./bin/ara591 grafico assets/grafico.svg

serve:
	./bin/ara591 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara591 demo > /dev/null
	./bin/ara591 analisar exemplo/clube.json --hoje 2026-12-15 > /dev/null
	./bin/ara591 grafico /tmp/grafico-591.svg
	diff assets/grafico.svg /tmp/grafico-591.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
