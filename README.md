# Streaming Text Analyzer CLI

Minimal scaffold for a file-streaming CLI assessment program.

## Usage

```bash
python3 main.py <text-file-name>.txt
```

The program prints exactly one line in this format:

```text
<value1>,<value2>,<value3>
```

Current placeholder algorithm returns:
1. line count
2. word count
3. character count

All values are emitted as strings in the fixed order above.

## Replace the algorithm

Update `analyze_stream(lines)` in `main.py` with your special algorithm, keeping the return shape:

```python
tuple[str, str, str]
```
