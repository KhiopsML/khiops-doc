# The Khiops Native Interface

The Khiops Native Interface (KNI) provides a shared library with a C API for integrating Khiops models into information systems. It lets you deploy models without passing input and output files to the Khiops tool in batch mode. See [**this tutorial**][Documentation] for an introduction to dictionary files, dictionaries, database files and deployment.

[Documentation]: ../tutorials/kdic_intro.md

The Khiops deployment API is thus made public through a shared library. Therefore, a Khiops model can be deployed directly from any programming language, such as C, C++, Java, Python, Matlab, etc. This enables real time model deployment without the overhead of temporary data files or launching executables. This is critical for certain applications, such as marketing or targeted advertising on the web.

See the [supported Khiops platforms](index.md#supported-platforms) and the [KNI tutorial](https://github.com/KhiopsML/KNI-tutorial/tree/{{ KHIOPS_VERSION }}) for installation instructions and examples.
