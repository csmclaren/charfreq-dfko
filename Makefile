CHARFREQ_TOOLS_ROOT ?= ../charfreq-tools
CHARFREQ_TOOLS_VERSION := 0.1.0
CHARFREQ_TOOLS_FOUND := $(shell cat $(CHARFREQ_TOOLS_ROOT)/VERSION 2>/dev/null)

ifneq ($(CHARFREQ_TOOLS_FOUND),$(CHARFREQ_TOOLS_VERSION))
$(error charfreq-tools $(CHARFREQ_TOOLS_VERSION) is required in $(CHARFREQ_TOOLS_ROOT) (found: $(or $(CHARFREQ_TOOLS_FOUND),none)); clone it there at tag v$(CHARFREQ_TOOLS_VERSION), or set CHARFREQ_TOOLS_ROOT to its folder)
endif

.PHONY: all clean input output

all: input output

include $(CHARFREQ_TOOLS_ROOT)/common.mk

INPUT := input/Keystrokes.zip
INPUT_SHA256 := 5fb217e0e1273017a6789c5c7ebcc00eed624f2f6426c284da2077a88e270420
ORDERS := 1
OUTPUT_NGRAMS_NC := $(foreach N,$(ORDERS),output/$(N)-grams.tsv)
OUTPUT_NGRAMS_UC := $(foreach N,$(ORDERS),output/$(N)-grams-uc.tsv)
OUTPUT_NGRAMS := $(OUTPUT_NGRAMS_NC) $(OUTPUT_NGRAMS_UC)
OUTPUT_NGRAMS_WITH_C_AND_P := $(OUTPUT_NGRAMS:%.tsv=%-with-c-and-p.tsv)
OUTPUT := output/dfko.tsv $(OUTPUT_NGRAMS) $(OUTPUT_NGRAMS_WITH_C_AND_P)
PATTERNS := _keystrokes\.txt$$

clean: clean-output

input: $(INPUT)

$(INPUT): | input-dir
	curl --fail --location --max-time 3600 --output $@ https://userinterfaces.aalto.fi/136Mkeystrokes/data/Keystrokes.zip
	echo '$(INPUT_SHA256)  $@' | shasum -a 256 --check --quiet

output: $(OUTPUT)

output/dfko.tsv: $(INPUT) dfko.py $(CHARFREQ_TOOLS_ROOT)/util.py | output-dir
	PYTHONPATH=$(CHARFREQ_TOOLS_ROOT) uv run dfko.py \
		$(INPUT) \
		output/ \
		$(foreach pattern,$(PATTERNS),'$(pattern)')

$(OUTPUT_NGRAMS): output/dfko.tsv ;

output/%-with-c-and-p.tsv: output/%.tsv $(CHARFREQ_TOOLS_ROOT)/append-c-and-p
	$(CHARFREQ_TOOLS_ROOT)/append-c-and-p 2 < $< > $@
