<!-- Transform the pre-release version for the Rocky package
{% set ROCKY_KHIOPS_VERSION = KHIOPS_VERSION.replace("-", "_") %}
-->
# The Khiops Application (No-Code Environment)

## Simplifying Data Science for Everyone

Our intuitive, user-friendly desktop interface is designed for people who may not be familiar with Python or scikit-learn, as well as for users who prefer the convenience of a standalone graphical user interface (GUI) for data manipulation. With the Khiops application, advanced data analytics is just a few clicks away, along with easy system integration.


## Download & Installation

See the [supported Khiops platforms](index.md#supported-platforms), then follow the procedure for your operating system.
For further details, refer to [README][readme] and [WHATSNEW][whatsnew].

=== "Windows"
    The :material-microsoft-windows: Khiops installer automatically installs the Khiops application, all its dependencies, plus some data samples formatted as expected by Khiops, and the Khiops Visualization application.

    The Khiops application includes two tools : Khiops and Khiops Coclustering

    The new Khiops Visualization application replaces both the previous Khiops Visualization and Covisualization applications. **We recommend uninstalling them before proceeding with the installation.**
    The 2-in-1 Khiops Visualization appplication allows you to open both analyses produced by Khiops and those produced by Khiops Coclustering.

    [:material-download: Download for Windows](https://github.com/KhiopsML/khiops/releases/download/{{ KHIOPS_VERSION }}/khiops-{{ KHIOPS_VERSION }}-setup.exe){ .md-button .md-button--primary }

=== "Ubuntu / Debian"
    Installing the Khiops desktop application involves two packages:

    - `khiops-core`: This is a lightweight package without a GUI, documentation, or samples. It is intended for advanced settings, servers, and Docker images.
    - `khiops`: This package requires `khiops-core` and is the full version of Khiops, containing the GUI and documentation.

    Unlike the Windows installer, **the Khiops Visualization application is not included.**

    Install both packages as follows:

    ``` sh
    sudo apt-get update -y && sudo apt-get install wget -y && \
    source /etc/os-release && \
    ARCH=$(dpkg --print-architecture) && \
    TEMP_DEB_CORE="$(mktemp --suffix=.deb)" && \
    TEMP_DEB_KHIOPS="$(mktemp --suffix=.deb)" && \
    wget -O "$TEMP_DEB_CORE" "https://github.com/KhiopsML/khiops/releases/download/{{ KHIOPS_VERSION }}/khiops-core-openmpi_{{ KHIOPS_VERSION }}-1-${VERSION_CODENAME}.${ARCH}.deb" && \
    wget -O "$TEMP_DEB_KHIOPS" "https://github.com/KhiopsML/khiops/releases/download/{{ KHIOPS_VERSION }}/khiops_{{ KHIOPS_VERSION }}-1-${VERSION_CODENAME}.${ARCH}.deb" && \
    chmod a+r "$TEMP_DEB_CORE" "$TEMP_DEB_KHIOPS" && \
    sudo apt-get install -y "$TEMP_DEB_CORE" "$TEMP_DEB_KHIOPS" && \
    rm -f "$TEMP_DEB_CORE" "$TEMP_DEB_KHIOPS"
    ```

    If you need the Khiops samples, you can download them from
    <a href="https://github.com/KhiopsML/khiops-samples/releases/download/{{ KHIOPS_SAMPLES_VERSION }}/khiops-samples-{{ KHIOPS_SAMPLES_VERSION }}.zip        ">
    here</a>, or run the following commands:
    ```sh
    TEMP_SAMPLES="$(mktemp)" && \
    wget -O "$TEMP_SAMPLES" "https://github.com/KhiopsML/khiops-samples/releases/download/{{ KHIOPS_SAMPLES_VERSION }}/khiops-samples-{{ KHIOPS_SAMPLES_VERSION }}.zip" && \
    mkdir -p ~/khiops_data/samples && \
    unzip "$TEMP_SAMPLES" -d ~/khiops_data/samples && \
    rm -f $TEMP_SAMPLES
    ```

=== "Rocky Linux"
    Installing the Khiops desktop application involves two packages:

    - `khiops-core`: This is a lightweight package without a GUI, documentation, or samples. It is intended for advanced settings, servers, and Docker images.
    - `khiops`: This package requires `khiops-core` and is the full version of Khiops, containing the GUI and documentation.

    Unlike the Windows installer, **the Khiops Visualization application is not included.**

    Install both packages as follows:

    ``` sh
    sudo yum update -y && sudo yum install wget python3-pip -y && \
    CENTOS_VERSION=$(rpm -E %{rhel}) && \
    TEMP_RPM="$(mktemp --suffix=.rpm)" && \
    TEMP_RPM_KHIOPS="$(mktemp --suffix=.rpm)" && \
    wget -O "$TEMP_RPM" "https://github.com/KhiopsML/khiops/releases/download/{{ KHIOPS_VERSION }}/khiops-core-openmpi-{{ ROCKY_KHIOPS_VERSION }}-1.el${CENTOS_VERSION}.x86_64.rpm" && \
    wget -O "$TEMP_RPM_KHIOPS" "https://github.com/KhiopsML/khiops/releases/download/{{ KHIOPS_VERSION }}/khiops-{{ ROCKY_KHIOPS_VERSION }}-1.el${CENTOS_VERSION}.x86_64.rpm" && \
    sudo yum install "$TEMP_RPM" "$TEMP_RPM_KHIOPS" -y && \
    rm -f "$TEMP_RPM" "$TEMP_RPM_KHIOPS"
    ```

    If you need the Khiops samples, you can download them from
    <a href="https://github.com/KhiopsML/khiops-samples/releases/download/{{ KHIOPS_SAMPLES_VERSION }}/khiops-samples-{{ KHIOPS_SAMPLES_VERSION }}.zip        ">
    here</a>, or run the following commands:
    ```sh
    TEMP_SAMPLES="$(mktemp)" && \
    wget -O "$TEMP_SAMPLES" "https://github.com/KhiopsML/khiops-samples/releases/download/{{ KHIOPS_SAMPLES_VERSION }}/khiops-samples-{{ KHIOPS_SAMPLES_VERSION }}.zip" && \
    mkdir -p ~/khiops_data/samples && \
    unzip "$TEMP_SAMPLES" -d ~/khiops_data/samples && \
    rm -f $TEMP_SAMPLES
    ```

=== "macOS"
    Download the DMG for your Mac:

    [:material-download: Apple Silicon (ARM)](https://github.com/KhiopsML/khiops/releases/download/{{ KHIOPS_VERSION }}/Khiops-{{ KHIOPS_VERSION }}-arm64.dmg){ .md-button .md-button--primary }
    [:material-download: Intel (x86-64)](https://github.com/KhiopsML/khiops/releases/download/{{ KHIOPS_VERSION }}/Khiops-{{ KHIOPS_VERSION }}-x86_64.dmg){ .md-button .md-button--primary }

    Open the downloaded DMG and drag the Khiops and Khiops Coclustering applications to the Applications folder. The bundle also includes Khiops Visualization, for viewing results from both applications.

    !!! important "Parallel execution"
        Installing Open MPI is strongly recommended to enable Khiops to run in parallel. Without it, Khiops runs sequentially. Install [Homebrew](https://brew.sh) if needed, then run in Terminal:

        ```sh
        brew install open-mpi
        ```


You can find all versions on the [releases page][releases].

## Documentation

For comprehensive guides on using the Khiops application and its GUI:

- [**Khiops Guide**][khiops-guide], for analyses produced by Khiops tool (supervised and unsupervised analyses)
- [**Khiops Coclustering Guide**][coclustering-guide], for analyses produced by Khiops Coclustering tool (unsupervised coclustering analyses)



## What You Should Know

You can consult the limitations and known issues for your operating system:

=== "Users on :material-microsoft-windows: Windows"
    !!! warning
        The Khiops installer relies on embedded installers for Java and MPI. Antivirus software may remove executable files (.exe, .jar) during installation. In this case, **you should add exceptions to your antivirus software or disable it during installation.**
    !!! warning
        On some machines, reinstalling Khiops may unexpectedly discard the existing Khiops installation directory. In that case, uninstall Khiops before reinstalling it.
    !!! warning
        In some companies, programs are blocked by the Windows AppLocker group policy. In this case, install Khiops in a recommended directory or run it as administrator.

## Screenshots

<div class="text-center">
    <img style="max-width:400px; width: -webkit-fill-available; display: inline-block;" src="/assets/images/feature_eng_pane.png">
    <img style="max-width:400px; width: -webkit-fill-available; display: inline-block;" src="/assets/images/database_pane.png">
</div>


[khiops-guide]: ../ui-docs/khiops.md
[coclustering-guide]: ../ui-docs/coclustering.md
[releases]: https://github.com/KhiopsML/khiops/releases
[readme]: https://raw.githubusercontent.com/KhiopsML/khiops/refs/tags/{{ KHIOPS_VERSION }}/packaging/common/khiops/README.txt
[whatsnew]: https://raw.githubusercontent.com/KhiopsML/khiops/refs/tags/{{ KHIOPS_VERSION }}/packaging/common/khiops/WHATSNEW.txt
