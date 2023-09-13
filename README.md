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
 - `git commit`: makes a _checkpoint_ in your current branch.
 - `git push/pull`: pushes changes/pulls changes between local and remote.

 Check out [atlassian's git cheatsheet](https://www.google.com/url?sa=t&rct=j&q=&esrc=s&source=web&cd=&ved=2ahUKEwjY9qjGkKiBAxULXaQEHUUzCaYQFnoECBgQAQ&url=https%3A%2F%2Fwww.atlassian.com%2Fdam%2Fjcr%3A8132028b-024f-4b6b-953e-e68fcce0c5fa%2Fatlassian-git-cheatsheet.pdf&usg=AOvVaw2TdLUeHteS2YU_G9u_-6nP&opi=89978449).
