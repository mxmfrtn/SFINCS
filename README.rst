mxmfrtn/SFINCS
==============

This GPL-3.0 fork of `Deltares SFINCS <https://github.com/Deltares/SFINCS>`__
provides a standalone NVIDIA GPU build, a regression runner that verifies GPU
execution, and corrections to spatial forcing and Green–Ampt infiltration.

GPU quick-start (Linux x86-64)
------------------------------

Use an NVIDIA GPU with a working driver, Git, Bash, GCC/G++, GNU make, Autotools
and NetCDF-C development files. The tested combination is NVIDIA HPC SDK 26.11
with CUDA 13.4. Start with a checkout in a path without spaces:

.. code-block:: bash

   git clone --branch dev https://github.com/mxmfrtn/SFINCS.git
   cd SFINCS

Follow the `dependency installation steps <docs/fork/development.md>`__ to set
``SDK`` and, for the tested package versions, ``TOOLS``. Then build and run
an existing model in its own directory:

.. code-block:: bash

   tests/regression/build.sh HEAD gpu .runtime/dev-gpu
   solver="$PWD/.runtime/dev-gpu/sfincs"
   export LD_LIBRARY_PATH="$SDK/compilers/lib${TOOLS:+:$TOOLS/lib}${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
   (cd /path/to/model && ACC_DEVICE_TYPE=nvidia NVCOMPILER_ACC_NOTIFY=1 "$solver" > console.log 2>&1)

Check for CUDA kernel launches in ``console.log`` and normal completion in
``sfincs.log``. The `GPU guide <docs/fork/gpu.md>`__ shows how to match the
running process to the selected device. To test the build without your own
model, run the `CPU/GPU regression cases <docs/fork/validation.md>`__.

To register the executable with MRRpy 1.1.1, use a shell with MRRpy installed
and a separate registry. The standalone build and regression tests need no MRRpy.

.. code-block:: bash

   export MRRPY_HOME="$PWD/.runtime/mrrpy-dev"
   MRRpy install-sfincs --program "$solver"

Fork changes and validation
---------------------------

**Why the build matters for culverts.** On Deltares v2.5.0 Hautacam, an earlier
MRRpy-registered NVIDIA HPC SDK 25.3 build crashed on three cases: a circular
culvert, a rectangular culvert, and a simple bidirectional connection. A clean
SDK 26.11/CUDA 13.4 build passed all three with the same model inputs and
Deltares’ existing structure code. Both barrels ran full under outlet control.
The `validation record <docs/fork/validation.md>`__ gives the discharge
comparisons with the official CPU reference.

**Changes to infiltration.** Relative to Deltares baseline ``20eb822``, the
fork corrects two cases in the Green–Ampt calculation:

- When rainfall stops, infiltration drops to zero while soil recovery continues.
  This eliminated 1.092253 m³ of spurious loss during the dry minute in the CPU test.
- Cells with zero saturated hydraulic conductivity take up no water, including
  on the first wet step. The initial rate at the sealed observation station fell
  from 4 to 0 mm/h in the CPU test.

The baseline also includes `Deltares commit 74b1333 <https://github.com/Deltares/SFINCS/commit/74b133394308e8b21ad60ad043ba09098afcd4c3>`__,
which copies current and maximum cell volumes and cumulative infiltration from
the GPU before the corresponding output is written.

**Spatial forcing.** NetCDF weather coordinates now denote sample centres.
Remove any manual half-cell compensation. Uncovered rainfall cells and invalid
river receivers stop initialization by default. See the
`forcing guide <docs/input_forcing.rst>`__ for the two independent overrides.

**Upstream compatibility.** NetCDF forcing times in minutes now retain
fractional minutes during conversion. BMI callers that change the bed must
migrate from ``update_zbuv`` to ``update_bed_level``. See the
`interface changes <docs/fork/development.md>`__ before updating a coupled model.

**Current validation.** Solver source tree ``fa1e961`` passed 52 cases per target
on CPU and GPU, including 17 expected startup rejections. The 35 successful GPU runs
recorded kernel launches and the solver PID on the selected device. The
`validation record <docs/fork/validation.md>`__ includes the discharge and
water-balance comparisons. See the `fork guides <docs/fork/index.md>`__ and
`original SFINCS manual <https://sfincs.readthedocs.io/en/latest/>`__.

**Acknowledgements**

mxmfrtn/SFINCS acknowledges the developers of `MRRpy <https://github.com/SauravBhattarai19/MRRpy>`__ for their work facilitating GPU-enabled SFINCS execution. Their implementation provided a valuable starting point for the GPU investigations, testing and subsequent solver improvements developed within mxmfrtn/SFINCS.

**References**

Bhattarai, S., Pradhan, N. R., and Talchabhadel, R. (2026). MRRpy: A modular Python model for distributed rainfall–runoff, flood routing, and inundation mapping (version 1.1.1) [Computer software]. https://github.com/SauravBhattarai19/MRRpy

See `credits and licence notices <docs/fork/acknowledgements.md>`__ and the original SFINCS references below.

----

=========================================
SFINCS: Super-Fast INundation of CoastS 
=========================================

|website| |docs_latest| |docs_stable| |license| |doi| |journal|

What is SFINCS?
-------------------------------------------------------
SFINCS is Deltares' new open-source, open-access reduced-complexity model designed for super-fast modelling of compound flooding events in a dynamic way!

Deltares is a not-for-profit independent institute for applied research in the field of water, subsurface and infrastructure. 

Why SFINCS?
-------------------------------------------------------
Compound flooding during extreme events can result in tremendous amounts of property damage and loss of life. Early warning systems and multi-hazard risk analysis can reduce these impacts. However, traditional approaches either do not involve relevant physics or are too computationally expensive to do so for large stretches of coastline. The SFINCS model is a new reduced-complexity engine recently developed by Deltares, that is capable of simulating compound flooding including a high computational efficiency balanced with good accuracy.


Acknowledge our efforts when using SFINCS for your own work
-----------------------------------------------------------
When using SFINCS in your research or projects, please cite the relevant papers and the DOI of the release you used, and acknowledge Deltares, HydroMT-SFINCS, SFINCS and its open-source community.
SFINCS is brought to you by the collaborative efforts of the Deltares team and the wider SFINCS and HydroMT-SFINCS open-source, open-access community.
Developing excellent software takes significant time and effort, and funding, from Deltares and partners.

We greatly appreciate any acknowledgment and support from the community when using SFINCS in your work.
By doing research and projects together, involving us in papers and research proposals, getting help through SFINCS service contracts, following trainings, sharing bugfixes and improvements - we all benefit and contribute to the continued development and success of SFINCS.
We thank all contributors and users for their support and engagement with SFINCS, and we are very busy fulfilling our ambition:

**Making the best, fit-for-purpose, fast open-source compound flood model – in the world!**

Milestones
-------------------------------------------------------

During the 2026 Delft Software Days we celebrated:

 - 10 years of SFINCS, started in 2016 by Maarten van Ormondt
 - SFINCS' 5th user days, as part of Deltares' Delft Software Days
 - 250 SFINCS scholar citations
 - and 2000+ executable downloads!

.. image:: docs/movies/Hautacam_2026_02_release.gif
   :alt: The SFINCS logo flooding on a quadtree mesh, simulated with SFINCS
   :target: https://sfincs.readthedocs.io/en/latest/

How to cite?
-------------------------------------------------------
To reference the software please use the the DOI provided in the SFINCS badge that points to the latest release: |doi|

The following paper presents the introduction of SFINCS:

   Leijnse, T., van Ormondt, M., Nederhoff, K., & van Dongeren, A. (2021). Modeling compound flooding in coastal systems using a computationally efficient reduced-physics solver: Including fluvial, pluvial, tidal, wind-      and wave-driven processes. Coastal Engineering, 163, 103796. https://doi.org/10.1016/j.coastaleng.2020.103796

   van Ormondt, M., Leijnse, T., de Goede, R., Nederhoff, K., and van Dongeren, A. (2025). Subgrid corrections for the linear inertial equations of a compound flood model – a case study using SFINCS 2.1.1 Dollerup release, Geosci. Model Dev., 18, 843–861, https://doi.org/10.5194/gmd-18-843-2025

   van Ormondt, M., Leijnse, T., Nederhoff, K., de Goede, R., van Dongeren, A., Bovenschen, T., van Asselt, K., Roelvink, D., Reyns, J., & van der Lugt, M. (2025). SFINCS: Super-Fast INundation of CoastS model (Versions 2.3.0 mt Faber Release 2025.02) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.17651112

How do I get SFINCS?
-------------------------------------------------------
Download the latest windows executable here: https://download.deltares.nl/sfincs

Get the Docker of version of SFINCS to run on Mac, Linux or HPC here: https://hub.docker.com/r/deltares/sfincs-cpu

docker pull deltares/sfincs-cpu:sfincs-v2.5.0-Hautacam-Release

Where do I find more information about SFINCS?
-------------------------------------------------------
For general information see: https://www.deltares.nl/en/software/sfincs/

Find the user manual and more information on: https://sfincs.readthedocs.io/en/latest/

How to contribute?
-------------------------------------------------------
If you find any issues in the code or documentation feel free to leave an issue on the `github issue tracker. <https://github.com/Deltares/SFINCS/issues>`_
You can find information about how to contribute to the SFINCS model at our `contributing page. <https://sfincs.readthedocs.io/en/latest/example.html#contributing>`_

SFINCS seeks active contribution from the hydro modelling community, so feel free to add something to our docs or model code, or reach out to 'sfincs@deltares.nl'!

How to ask questions to other users?
-------------------------------------------------------
For the SFINCS model itself, questions to fellow users can be asked in the SFINCS `github discussion board section <https://github.com/Deltares/SFINCS/discussions>`__. 

Questions to fellow users regarding model building with the Python toolbox HydroMT-SFINCS can be asked in the HydroMT-SFINCS `github discussion board section <https://github.com/Deltares/hydromt_sfincs/discussions>`__. 

Licensing conditions source code?
-------------------------------------------------------
This source code is available open source under GNU GPL-3.0 license, see attached.
This means (summarised, for details always read license):

- Permissions: Commercial use, Distribution, Modification, Patent use, Private use
- Conditions: Disclose source, License and copyright notice, Same license (so no distributing closed source versions), State changes
- Limitations: No liability, no warranty

SFINCS makes use of several third-party codes and libraries, which are subject to their respective licenses:

- SnapWave (``source/src/snapwave/``): GNU LGPL-2.1, see ``source/src/snapwave/LICENSE``. Copyright Dano Roelvink / IHE Delft. Parts of the SnapWave code are adapted from XBeach (copyright UNESCO-IHE, Deltares and Delft University). SFINCS-SnapWave comes with modifications of and additions to SnapWave by Deltares (copyright Deltares). The header of each file lists its copyright holders.
- NetCDF-Fortran 4.6.1 (``source/third_party_open/netcdf/netcdf-fortran-4.6.1/``): copyright University Corporation for Atmospheric Research/Unidata, BSD-style license, see ``COPYRIGHT`` in that folder; the Fortran 2003 interfaces are under Apache-2.0, see ``F03Interfaces_LICENSE``.
- NetCDF-C 4.9.2 (Windows binaries in ``source/third_party_open/netcdf/netCDF 4.9.2/``): copyright UCAR/Unidata, BSD-style license. These binaries include HDF5, HDF4, zlib, libcurl and libjpeg, each under its own permissive license.
- TOML-Fortran (``source/third_party_open/utils/toml-f/``): copyright Sebastian Ehlert, dual-licensed under Apache-2.0 or MIT, see ``LICENSE-Apache`` and ``LICENSE-MIT`` in that folder.
- ``hpsort_eps`` heapsort (``source/third_party_open/utils/hpsort_eps.f90``): from EPW / Quantum ESPRESSO, copyright Samuel Poncé, Roxana Margine, Carla Verdi, Feliciano Giustino, Jesse Noffsinger and Brad Malone, GNU GPL.
- Astronomical tide routines (``source/third_party_open/Delft3D/astro.f90``): from Delft3D, copyright Stichting Deltares, GNU GPL-3.0.

SnapWave and the other libraries are integrated into SFINCS, which as a whole is distributed under GNU GPL-3.0, as above.

Licensing conditions executables?
-------------------------------------------------------
The SFINCS pre-compiled executables on Windows and Docker(linux) are available under the conditions as indicated when downloading SFINCS from https://download.deltares.nl/sfincs.

SFINCS is available under Deltares Freeware license without monetary fee, meaning (summarised, for details always read license):

- Permissions: Commercial use allowed, Research publishing allowed, no distribution, no modification
    	- IP, ownership: Deltares owns the copyright to SFINCS Software and the Deltares Software Documentation
- Conditions: Disclose source, License and copyright notice, Same license (so no distribution of closed source versions), no changes
- Limitations: No liability, no warranty
- Support: Deltares will only provide any maintenance and/or support for SFINCS Software as part of separate project and/or a maintenance Agreement as agreed with Deltares

Acknowledgments
-------------------------------------------------------
SFINCS is developed and maintained by Deltares, with contributions from the wider open-source community. We thank all contributors and users for their support and engagement with SFINCS.
In particular, we want to thank our special collaborators and user contributions by:

- Danish Coastal Authority
- USGS
- ONR
- CDR
- UCSC
- University of Cantabria
- IHE Cantabria
- Institute for Environmental Studies (IVM) of VU Amsterdam
- Rutgers University
- IHE Delft
- TU Delft
- IMDC

(We try to acknowledge all contributors, but apologize if anyone is missing - please let us know.)

Also, we want to thank our TKI Joint Industry project partners for their valuable contributions and collaboration:

- Svasek - HKV
- CDR
- Fathom
- IHE Delft
- UC Santa Cruz
- Guy Carpenter - Marsh RE
- IMDC
- Kystdirektoratet (Danish Coastal Authority)
- AON
- Covea
- Shelf Models
- CBCL
- The Water Institute
- Deltares

This project is part of the TKI subsidy program of the Dutch Ministry of Economic Affairs.
For more info see: 
https://publicwiki.deltares.nl/spaces/TKIP/pages/343966166/DEL194+-+TKI+SFINCS+-+DROMOS


.. figure:: https://user-images.githubusercontent.com/28528822/200898347-d4016571-f3c7-4257-b59c-86aa1e97a699.png
   :width: 800px
   :align: center   
   
.. |website| image:: https://github.com/Deltares/SFINCS/blob/main/docs/figures/Deltares_logo_D-blauw_RGB.svg
    :target: https://www.deltares.nl/en/software-and-data/products/sfincs
    :alt: Website
    :width: 80px

.. |docs_latest| image:: https://img.shields.io/badge/docs-latest-brightgreen.svg
    :target: https://sfincs.readthedocs.io/en/latest
    :alt: Latest developers docs

.. |docs_stable| image:: https://img.shields.io/badge/docs-stable-brightgreen.svg
    :target: https://sfincs.readthedocs.io/en/v2.0.3_cauberg_release/
    :alt: Stable docs last release

.. |license| image:: https://img.shields.io/github/license/Deltares/SFINCS
    :alt: License
    :target: https://github.com/Deltares/SFINCS/blob/main/LICENSE    

.. |doi| image:: https://zenodo.org/badge/DOI/10.5281/zenodo.10118583.svg
    :alt: Zenodo
    :target: https://doi.org/10.5281/zenodo.10118583

.. |journal| image:: https://github.com/Deltares/SFINCS/blob/main/docs/figures/SFINCS_logo.svg
    :alt: Elsevier
    :target: https://doi.org/10.1016/j.coastaleng.2020.103796    
    :width: 30px
