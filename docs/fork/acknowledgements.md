# Acknowledgements and references

Deltares, the SFINCS developers and community created the original solver. Retain the [GPL-3.0 licence](../../LICENSE), source headers and the [original references and third-party notices](../../README.rst). Cite the release actually used and identify the fork revision separately. SnapWave and bundled dependencies retain their own terms. mxmfrtn/SFINCS is independent and claims no endorsement by Deltares or the MRRpy developers.

## MRRpy

Saurav Bhattarai, Nawa Raj Pradhan and Rocky Talchabhadel developed MRRpy. Its Linux installer and registration workflow enabled the initial GPU experiments. The standalone build adapts compiler selection, OpenACC flags and the NetCDF compatibility define from the [1.1.1 installer](https://github.com/SauravBhattarai19/MRRpy/blob/v1.1.1/MRRpy/core/inundation/sfincs_install.py). The solver changes and standalone regression runner are maintained here. No MRRpy package is bundled.

[Recommended software citation](https://mrrpy.readthedocs.io/en/latest/about/)

Bhattarai, S., Pradhan, N. R., and Talchabhadel, R. (2026). MRRpy: A modular Python model for distributed rainfall–runoff, flood routing, and inundation mapping (version 1.1.1) [Computer software]. https://github.com/SauravBhattarai19/MRRpy

### MRRpy 1.1.1 licence notice

```text
MIT License

Copyright (c) 2026 Saurav Bhattarai

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

```
