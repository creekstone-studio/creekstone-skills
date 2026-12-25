# Showcase — Pytest skeleton derived from a public function signature

Derives boundary cases from type hints and exception handling without executing the source.

```bash
python3 scripts/tdd_scaffold.py calc.py
```

```text
# Auto-generated skeleton by tdd-test-scaffold; fill in assertions before running.
import pytest
import module_under_test

# TODO(nominal): divide complexity=2
def test_divide_nominal():
    # Arrange inputs for a, b
    # assert module_under_test.divide(...) == <expected>
    pytest.skip('fill in assertion')

# TODO(a_zero_and_negative): divide complexity=2
def test_divide_a_zero_and_negative():
    # Arrange inputs for a, b
    # assert module_under_test.divide(...) == <expected>
    pytest.skip('fill in assertion')

# TODO(b_zero_and_negative): divide complexity=2
def test_divide_b_zero_and_negative():
    # Arrange inputs for a, b
    # assert module_under_test.divide(...) == <expected>
    pytest.skip('fill in assertion')

# TODO(invalid_input_raises): divide complexity=2
def test_divide_invalid_input_raises():
    # Arrange inputs for a, b
    # assert module_under_test.divide(...) == <expected>
    pytest.skip('fill in assertion')
```
