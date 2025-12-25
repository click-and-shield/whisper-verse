# Whisper Verse

## Introduction

This project implements a form of keyed generative steganography, where a coherent, 
automatically generated text encodes a hidden message retrievable only with a secret key.

This tool implements a straightforward algorithm designed to generate a cover message, known as the **haystack**, 
to conceal a secret message, referred to as the **needle**. The concealment process involves embedding specific 
word combinations—derived from predefined lists—into the haystack. To extract the secret message, the user must 
provide the original word lists, which function as the **secret key**.

## Limitations

While this project stands as a proof of concept, achieving a more efficient implementation 
would require extensive LLM resources.

## How it works

### Overview

The cover message is generated according to the following algorithmic process:

1. **Combination Synthesis**: The algorithm first generates various word combinations derived from the provided source lists.
2. **Binary Encoding**: The "needle" (the hidden data) is converted into its binary representation, resulting in a sequence of bits.
3. **Haystack Construction**: For each bit in the sequence, the algorithm performs the following:
    - **Selection**: A word combination is selected based on the bit's value:
        - If the bit is **0**, a combination at an **even index** is chosen.
        - If the bit is **1**, a combination at an **odd index** is chosen.
    - **Sentence Generation**: A Large Language Model (LLM) is tasked with crafting a natural sentence that incorporates the selected word combination.
    - **Assembly**: The resulting sentence is appended to the growing "haystack."
4. **Validation and Iterative Refinement**: Since the LLM may occasionally produce non-compliant sentences, the final haystack undergoes a verification phase. Any invalid sentences are iteratively reformulated by the LLM until the entire output satisfies the required criteria.

> **Note**: Consider a set of word combinations such as `[{car, blue}, {boat, red}, {car, yellow}]`.
> When tasked with generating a sentence for the pair `{car, blue}`, an LLM might produce:
> "_The car is blue and the driver wears a yellow hat_."
> Although the target words are present, this sentence is technically invalid because "yellow" belongs to a different combination (`{car, yellow}`).
>
> Keep in mind the following constraints:
> 1. **Density**: The number of words in a single combination is typically much smaller than the total vocabulary across all combinations. For instance, in the set `[{car, blue}, {boat, red}, {car, yellow}]`, each combination has 2 words, but the collective pool contains 6.
> 2. **Contextual Limits**: LLMs often struggle with exhaustive "negative" constraints (e.g., "do not use any words from this long list"). Large exclusion lists can lead to model confusion and degraded performance.
>
> Consequently, the prompt only instructs the LLM to include the specific words for the target combination. While this significantly improves reliability, there remains a slight, albeit improbable, chance that the model inadvertently includes a word belonging to another set.

### Detailed description

#### Presentation

Let's take an example:

    needle: "Hello World!"

Lists of words:

- `[Pastel-Pink, Baby-Blue, Mint-Green, Lavender, Peach, Pale-Yellow, Powder-Blue, Lilac, Soft-Coral, Sky-Blue]`
- `[Rose, Tulip, Daisy, Lily, Orchid, Violet, Peony, Iris, Poppy, Marigold]`
- `[Forest, Desert, Tundra, Savannah, Grassland, Wetland, Ocean, Reef, Glacier, River]`

List of (1000) combinations: [doc/combination.md](doc/combination.md) (generated with [generate-comb.py](doc/generate-comb.py))

> - The first combination of words (index 0 - even) is used to represent a bit whose value is 0.
> - The second combination of words (index 1 - odd) is used to represent a bit whose value is 1.
> - The third combination of words (index 2 - even) is used to represent a bit whose value is 0.
> - The fourth combination of words (index 3 - odd) is used to represent a bit whose value is 1.
> - ...

#### Conversion of the needle into a binary representation

First, we convert the needle is converted into a binary representation:

The 16 first bits of the binary representation represent the length, in bytes, of the needle.

```
0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0
```

The length of the needle is: `2^0*0 + 2^1*0 + 2^2*1 + 2^3*1 = 12 bytes`.

> Indeed, the string of characters "Hello World!" is 12 bytes long.

Then, the remaining (`12*8 = 96`) bits of the binary representation represent the needle itself.

| *byte*  | *binary representation*  | *char* |
|---------|--------------------------|--------|    
| byte 2  | [0, 1, 0, 0, 1, 0, 0, 0] | '`H`'  |
| byte 3  | [0, 1, 1, 0, 0, 1, 0, 1] | '`e`'  |
| byte 4  | [0, 1, 1, 0, 1, 1, 0, 0] | '`l`'  |
| byte 5  | [0, 1, 1, 0, 1, 1, 0, 0] | '`l`'  |
| byte 6  | [0, 1, 1, 0, 1, 1, 1, 1] | '`o`'  |
| byte 7  | [0, 0, 1, 0, 0, 0, 0, 0] | '` `'  |
| byte 8  | [0, 1, 0, 1, 0, 1, 1, 1] | '`W`'  |
| byte 9  | [0, 1, 1, 0, 1, 1, 1, 1] | '`o`'  |
| byte 10 | [0, 1, 1, 1, 0, 0, 1, 0] | '`r`'  |
| byte 11 | [0, 1, 1, 0, 1, 1, 0, 0] | '`l`'  |
| byte 12 | [0, 1, 1, 0, 0, 1, 0, 0] | '`d`'  |
| byte 13 | [0, 0, 1, 0, 0, 0, 0, 1] | '`!`'  |

#### Haystack construction

Finally, for each bit of the needle a sentence is generated using the combination of words that corresponds to the bit.

> The values of the first 12 bits (indexes 0 to 11) of the needle are 0.

- If the bit value is 0, then use the next [combination](doc/combination.md) at an *even* index.
- If the bit value is 1, then use the next [combination](doc/combination.md) at an *odd* index.

| *bit index* | *bit value* | combination index                                | *combination of words*           | *sentence generated by the LLM*                                             |
|-------------|-------------|--------------------------------------------------|----------------------------------|-----------------------------------------------------------------------------|
| 0           | 0           | 0 (the first combination whose index is *even*)  | [powder-blue, river, rose]       | Powder-blue shadows drift where river stones cradle a single rose.          |
| 1           | 0           | 2 (the second combination whose index is *even*) | [reef, sky-blue, violet]         | Beneath the reef a sky-blue hush cradles a drifting violet.                 |
| 2           | 0           | 4 (the third combination whose index is *even*)  | [baby-blue, grassland, marigold] | Along the baby-blue distance the grassland leans toward a waiting marigold. |
| ...         |             |                                                  |                                  |                                                                             |
| 12          | 1           | 1 (the first combination whose index is *odd*)   | [daisy, pastel-pink, savannah]   | Daisy dreams in pastel-pink over the savannah.                              |                             | 
| 13          | 1           | 3 (the second combination whose index is *odd*)  | [glacier, lily, soft-coral]      | Glacier light cradles a lily in soft-coral dusk.                            |
| 14          | 0           | 6 (the fourth combination whose index is *even*) | [glacier, lily, peach]           | Glacier winds serenade a lone lily beneath peach clouds.                    |
| ...         |             |                                                  |                                  |                                                                             |

The final haystack is generated by concatenating all the sentences generated by the LLM.

Examples:

| *list of words*                          | *combinations*                                     | *needle*                             | *haystack*                             |
|------------------------------------------|----------------------------------------------------|--------------------------------------|----------------------------------------|
| [config.1.yaml](test-data/config.1.yaml) | [combinations.1.txt](test-data/combinations.1.txt) | [message.txt](test-data/message.txt) | [output.1.txt](test-data/output.1.txt) |
| [config.2.yaml](test-data/config.2.yaml) | [combinations.2.txt](test-data/combinations.2.txt) | [message.txt](test-data/message.txt) | [output.2.txt](test-data/output.2.txt) |

## Run the example

### Requirements

You need:
- Python `3.10.12` or higher.
- A [OpenAI API key](https://platform.openai.com/account/api-keys).

> *Dependencies*:
> - pyyaml
> - openai
> - tiktoken

### Prepare the environment

- Create a virtual environment: `python -m venv .venv`
- Activate the virtual environment:
  * linux: `source .venv/bin/activate`
  * windows: `.venv\Scripts\activate.bat`
- Install the dependencies: `pip install -e .`.
- Verify that everything is working fine: `python -m unittest discover tests/`

> *Note*:
> - Create the file "requirements.txt": `pip freeze > requirements.txt`

### Run the scripts

#### Example 1

Hide the message:

    cd app
    python hide.py --verbose --token=/home/dev/.token --config ../test-data/config.1.yaml ../test-data/message.txt output.1.txt

Reveal the message:

    cd app
    python -u reveal.py --debug-dir "." --verbose --config=../test-data/config.1.yaml output.1.txt message.1.txt

* needle: [message.txt](test-data/message.txt)
* haystack: [output.1.txt](test-data/output.1.txt)
* configuration: [config.1.yaml](test-data/config.1.yaml)
* debug data: [debug.1.tar](test-data/debug.1.tar)

#### Example 2

Hide the message:

    cd app
    python hide.py --verbose --token=/home/dev/.token --config ../test-data/config.2.yaml ../test-data/message.txt output.2.txt

Reveal the message:

    cd app
    python -u reveal.py --debug-dir "." --verbose --config=../test-data/config.2.yaml output.2.txt message.2.txt

* needle: [message.txt](test-data/message.txt)
* haystack: [output.2.txt](test-data/output.2.txt)
* configuration: [config.2.yaml](test-data/config.2.yaml)
* debug data: [debug.2.tar](test-data/debug.2.tar)

