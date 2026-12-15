# qitap Python package

Core library for the QiTAP transmon analysis platform. See the repository
[README](../README.md) for installation, API usage, examples and model
limitations.

```python
from qitap.core import TransmonAnalyzer
analyzer = TransmonAnalyzer(Ej=15.0, Ec=0.25, f_r=6.1, g=0.05)
params = analyzer.get_parameters()
```
