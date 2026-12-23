LATEXCMD = pdflatex -no-shell-escape -halt-on-error -file-line-error -output-directory build/latex/
INDEXCMD = makeindex build/latex/kactl.idx
export TEXINPUTS=.:content/tex/:
export TEXMFHOME := $(CURDIR)/texmf
export max_print_line = 1048576

help:
	@echo "This makefile builds KACTL (KTH Algorithm Competition Template Library)"
	@echo ""
	@echo "Available commands are:"
	@echo "	make fast		- to build KACTL, quickly (only runs LaTeX once)"
	@echo "	make kactl		- to build KACTL"
	@echo "	make web-pdf		- to build KACTL for the snippets site (no test-session)"
	@echo "	make preprocess		- generate chapter TeX and snippets.json"
	@echo "	make check		- validate the notebook without writing files"
	@echo "	make web-index		- generate only snippets.json"
	@echo "	make web		- build the static site"
	@echo "	make clean		- to clean up the build process"
	@echo "	make veryclean		- to clean up and remove kactl.pdf"
	@echo "	make test		- to run all the stress tests in stress-tests/"
	@echo "	make test-relevant	- to run stress tests affected by changes vs BASE (default origin/main)"
	@echo "	make test-compiles	- to test compiling all headers"
	@echo "	make test-preprocess	- to run preprocessor unit tests"
	@echo "	make help		- to show this information"
	@echo "	make showexcluded	- list source files with no import line"
	@echo ""
	@echo "For more information see the file 'doc/README'"

# Repo-root copy plus the file GitHub Pages serves at /kactl.pdf.
INSTALL_PDF = cp build/latex/kactl.pdf kactl.pdf && mkdir -p web/public && cp kactl.pdf web/public/kactl.pdf

preprocess:
	python3 -m tools.kactl preprocess

check:
	python3 -m tools.kactl check

web-index:
	python3 -m tools.kactl web

web:
	cd web && npm run build

build/latex:
	mkdir -p $@

fast: preprocess | build/latex
	$(LATEXCMD) content/kactl.tex
	$(INSTALL_PDF)

kactl: test-session.pdf web-pdf

web-pdf: preprocess | build/latex
	$(LATEXCMD) content/kactl.tex
	$(LATEXCMD) content/kactl.tex
	$(INDEXCMD)
	$(LATEXCMD) content/kactl.tex
	$(INSTALL_PDF)

clean:
	rm -rf build/latex build/chapters

veryclean: clean
	rm -f kactl.pdf test-session.pdf web/public/kactl.pdf web/public/snippets.json

.PHONY: help fast kactl web-pdf preprocess check web web-index clean veryclean test test-relevant test-compiles test-preprocess showexcluded

test:
	./doc/scripts/run-all.sh .

test-relevant:
	./doc/scripts/run-relevant.sh .

test-compiles:
	./doc/scripts/compile-all.sh .

test-preprocess:
	python3 -m unittest discover -s tools/kactl/tests -t .

test-session.pdf: build/latex/test-session.pdf
	cp $< $@

build/latex/test-session.pdf: content/test-session/test-session.tex content/test-session/chapter.tex content/tex/kactlpkg.sty | build/latex
	$(LATEXCMD) content/test-session/test-session.tex

showexcluded:
	python3 -m tools.kactl showexcluded
