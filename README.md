# GenTT
Genetic Algorithm for University TimeTable Problem


## Branches

 - `main`: Backup/release branch, intended for the _big_ release versions of the project.
 - `dev`: Where we merge the changes of the code.
 - `<other-branches>`: Intended to be short-term, created to add features to the status of the project in the `dev` branch.

### Useful commands

 - `git status`: tells you _where you are_ in your developing branch, meaning in what _stage_ are the files of your branch at that point.
 - `git branch`: list (local) branches
 - `git checkout branch_name`: switches from current branch to `branch_name`.
 - `git checkout -b new_branch`: from the current branch, creates branch names `new_branch` and switches to it. You can test out for example creating a dummy branch, making some changes on it and switching back to source branch. The changes/new files should not be present on source branch, and you should be able to see them again if you switch back to the _changes_ branch.
 - `git add file_name`: git starts tracking changes in `file_name`.
 - `git commit -m "my comment"`: makes a _checkpoint_ in your current branch.
 - `git push/pull`: pushes changes/pulls changes between local and remote.

 Check out [atlassian's git cheatsheet](https://www.google.com/url?sa=t&rct=j&q=&esrc=s&source=web&cd=&ved=2ahUKEwjY9qjGkKiBAxULXaQEHUUzCaYQFnoECBgQAQ&url=https%3A%2F%2Fwww.atlassian.com%2Fdam%2Fjcr%3A8132028b-024f-4b6b-953e-e68fcce0c5fa%2Fatlassian-git-cheatsheet.pdf&usg=AOvVaw2TdLUeHteS2YU_G9u_-6nP&opi=89978449).

## Conda

I've installed anaconda. It's a tool that may be helpful for the future. The key benefit of this tool is that it helps keeping track of libraries and installed packages, and manage python `virtual environments`, so to avoid the classic "but it worked on my pc" situation. Documenting here just in case:

Always good to have some [cheat sheet](https://docs.conda.io/projects/conda/en/4.6.0/_downloads/52a95608c49671267e40c689e0bc00ca/conda-cheatsheet.pdf).

### Instalation

1. Downloaded installer's binaries and `sha256sum` from [this link](https://github.com/conda-forge/miniforge/).
2. Checked `sha` and `chmod` the `.sh` file.
3. Run it.
4. Added `source "${HOME}/mambaforge/etc/profile.d/conda.sh"` to my `.bashrc` file.
5. Added some default packages for envs in `mambaforge/.condarc`.

Some commands:
- `conda info` or `conda --version`.
- `conda update conda` to update itself.
- `conda create --name myenv` to create a virtual env, or create from file using `conda env create --file myenv.yml`.
- export env using `conda env export > myenv.yml`

## Packages

### Custom_schedule

Created a custom package to import classes. The package can be found in `custom_schedule/`. The key takeaways are:

- Created an empty `__init__.py` file in `custom_schedule/custom_schedule/` in order to be able to recognize the folder as a package. 
- Added the classes in separated files. The naming of the classes is important.
- Created a `custom_schedule/setup.py` for `pip` to use as a source file to build the package.
- `pip install ./custom_schedule` to install the custom package in the conda environment (needs to be activated).

> [!WARNING]  
> Please note that the `custom_schedule` package needs to be reinstalled after any changes made to it.

#### Tensor representation

- [Useful documentation](https://haosdent.gitbooks.io/tensorflow-document/content/api_docs/python/sparse_ops.html) for sparse tensors in tensorflow.
- [Useful info](https://www.boristhebrave.com/2021/01/01/compressed-sparse-fibers-explained/) about sparse tensor representation ==> Coordinate list format.
- [Sparse matrix](https://en.wikipedia.org/wiki/Sparse_matrix): Coordinate Format.



## Optimizers

> [!WARNING]  
> This section is under construction. 


Here we document the different optimizers/solvers used in this project.

### Gurobi

I have the following lines in my ~./bashrc file. I don't know/remember yet how I installed gurobi.

```{bash}
# Gurobi variables
export GUROBI_HOME="/opt/gurobi952/linux64"
export PATH="${PATH}:${GUROBI_HOME}/bin"
export LD_LIBRARY_PATH="${LD_LIBRARY_PATH}:${GUROBI_HOME}/lib"
export PATH="$HOME/.local/bin:$PATH"
```

Useful links:

- [License and installation for MacOS](https://www.gurobi.com/documentation/10.0/quickstart_mac/index.html).
- [Gurobi Pytho API overview](https://www.gurobi.com/documentation/10.0/refman/py_python_api_overview.html).
- [Gurobi Python API details](https://www.gurobi.com/documentation/10.0/refman/py_python_api_details.html).

#### Gurobi instalation for linux

Over the [gurobi page](https://www.gurobi.com), create an academic account, and download a "Named-User Academic" license. Install with `grbgetkey <key>`

#### Useful commands

- [model.read()](https://www.gurobi.com/documentation/10.0/refman/py_model_read.html): To load model files and model solutions.