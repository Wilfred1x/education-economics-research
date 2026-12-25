# Mathematical Methodology Guide

## 1. Constant-Dollar Deflation

$$W_{i,t}^{\text{real 2024}} = W_{i,t}^{\text{nominal}} \times \left(\frac{\text{ADJINC}_{i,t}}{1{,}000{,}000}\right) \times \left(\frac{\overline{\text{CPI-U}}_{2024}}{\overline{\text{CPI-U}}_{t}}\right)$$

## 2. Survey-Weighted Moments

Given observation $x_i$ and sampling weight $w_i = \text{PWGTP}_i$:

$$\bar{x}_w = \frac{\sum_{i=1}^n w_i x_i}{\sum_{i=1}^n w_i}, \qquad s_w^2 = \frac{\sum_{i=1}^n w_i (x_i - \bar{x}_w)^2}{\sum_{i=1}^n w_i}, \qquad n_{\text{eff}} = \frac{(\sum_i w_i)^2}{\sum_i w_i^2}$$

## 3. Mincer & Categorical Log-Linear Specifications

- **Baseline Mincer (M1):** $\ln(W_i) = \beta_0 + \beta_1 S_i + \beta_2 E_i + \beta_3 E_i^2 + \varepsilon_i$
- **M3 weeks-worked companion:** the existing M3 specification plus $\ln(\mathrm{WKWN}_i)$. Reported estimates are conditional earnings associations with 80-replicate SDR standard errors.
- **Peak Experience:** Setting $\frac{\partial \ln(W)}{\partial E} = \beta_2 + 2\beta_3 E = 0 \implies E^* = -\frac{\beta_2}{2\beta_3}$ (yielding $E^* \approx 31.7$ years in M1).
- **Halvorsen–Palmquist Exact % Effect:** $\%\Delta_k = (\exp(\hat{\gamma}_k) - 1) \times 100\%$ for any binary indicator coefficient $\hat{\gamma}_k$.

## 4. HC3 Heteroskedasticity-Robust Variance Estimator

$$\widehat{\text{Var}}_{\text{HC3}}(\hat{\boldsymbol{\beta}}) = (\mathbf{X}'\mathbf{X})^{-1}\left(\sum_{i=1}^n \frac{\hat{e}_i^2}{(1 - h_{ii})^2} \mathbf{x}_i \mathbf{x}_i'\right)(\mathbf{X}'\mathbf{X})^{-1}$$

where $h_{ii}$ is the $i$-th diagonal element of the hat matrix $\mathbf{H} = \mathbf{X}(\mathbf{X}'\mathbf{X})^{-1}\mathbf{X}'$. HC3 is recommended when Breusch–Pagan rejects homoskedasticity ($LM = 721.90, p = 5.13 \times 10^{-140}$).
