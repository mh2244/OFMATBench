#### Preamble ####
# Purpose: Write packages.bib with citations for R and every R package the
#   website uses, at the versions installed on the machine that renders it.
#   Runs automatically before each render (pre-render in _quarto.yml).
# Inputs: installed R packages.
# Outputs: website/packages.bib (generated; do not edit by hand).
# Requires: knitr.

pkgs <- c("base", "dplyr", "tidyr", "readr", "ggplot2", "scales", "knitr",
          "rmarkdown")

out <- "packages.bib"
knitr::write_bib(pkgs, file = out)

# Protect package names from case changes by the citation style:
# title = {ggplot2: Create ...}  ->  title = {{ggplot2}: Create ...}
bib <- readLines(out)
is_title <- grepl("^\\s*title = \\{", bib)
bib[is_title] <- sub(
  "title = \\{([A-Za-z0-9.]+):",
  "title = {{\\1}:",
  bib[is_title]
)
writeLines(bib, out)
