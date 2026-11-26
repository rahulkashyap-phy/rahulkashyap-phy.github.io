## Perturbation of TOV star and Tidal deformability:

Assume the ansatz background metric for a spherically symmetric system obtained from TOV equations as 
$$
d s^{2}=g^{(0)}_{\mu\nu}dx^\mu dx^\nu = -f(r) d t^{2}+h(r) d r^{2}+r^{2}\left(d \theta^{2}+\sin ^{2} \theta d \phi^{2}\right)
$$

Take $$f(r)=e^{\nu(r)}=e^{2\phi(r)}, h(r)=e^{\lambda(r)}$$ and $$u=e^{\nu/2}\partial_t$$ to be four-velocity. 

>Note: see the details from <<detail 'TOV Star'>>

Following [Hinderer 2008](https://doi.org/10.1086/533487), we perturb the background metric restricting to only $$l=2$$, static and even-parity perturbations, 
$$
g_{\mu\nu}=g^{(0)}_{\mu\nu}+h_{\mu\nu} \\

h_{\mu\nu}= 
\operatorname{diag}\left[-e^{\nu(r)} H_{0}(r), e^{\lambda(r)} H_{2}(r), r^{2} K(r), r^{2} \sin ^{2} \theta K(r)\right] Y_{2 m}(\theta, \varphi)
$$

and energy-momentum tensory together, $$\delta \rho, \delta p$$, we obtain the perturbed Einstein's equation. It follows that $$-H_2=H_0\equiv H$$

$$
\begin{array}{l}
H^{\prime \prime}+H^{\prime}\left\{\frac{2}{r}+e^{\lambda}\left[\frac{2 m(r)}{r^{2}}+4 \pi r(p-\rho)\right]\right\} 
+H\left[-\frac{6 e^{\lambda}}{r^{2}}+4 \pi e^{\lambda}\left(5 \rho+9 p+\frac{\rho+p}{d p / d \rho}\right)-{\nu^{\prime}}^2\right]=0
\end{array}
$$. 

By transforming to a different variable, $$y=\frac{r}{H}\frac{dH}{dr}$$, we obtain --

<<details sum:details src:"[img[nature-n-numbers_files/images/img_11.Nov.2020/image21.png]]
 [nature-n-numbers_files/images/img_11.Nov.2020/image21.png](nature-n-numbers_files/images/img_11.Nov.2020/image21.png)
 ([loc](nature-n-numbers_files/images/img_11.Nov.2020))">>
 
$$
\begin{aligned}
\frac{d y}{d r} &= -\frac{y^{2}}{r}- \frac{y}{r}
\left(\frac{r+4 \pi r^{3}(p-\epsilon)}{(r-2 m)}\right)+ \frac{4\left(m+4 \pi r^{3} p\right)^{2}}{r(r-2 m)^{2}}
+\frac{6}{r-2 m}-\frac{4 \pi r^{2}}{r-2 m}\left[5 \epsilon+9 p+\frac{(\epsilon+p)^{2}}{p \Gamma}\right] \\

\textrm{restoring G's and c's } \\

 &= -\frac{y^{2}}{r}- \frac{y}{r}
\left(\frac{r+4 \pi r^{3}(p-\epsilon)G/c^4}{(r-2 Gm/c^2)}\right)+ \frac{4\left(Gm/c^2+4 \pi r^{3} Gp/c^4\right)^{2}}{r(r-2 Gm/c^2)^{2}}
+\frac{6}{r-2 Gm/c^2} \\ 
& \qquad -\frac{4 \pi r^{2}}{r-2 Gm/c^2} \frac{G}{c^4} \left[5 \epsilon+9 p+\frac{(\epsilon+p)^{2}}{p \Gamma}\right]

\end{aligned}
$$

where $$
\textrm{Polytropic index:} \qquad \Gamma= \frac{\epsilon+p}{p}\frac{dp}{d\epsilon} 
$$

This equation needs to solved simultaneously with the TOV equations for $$p,m,\phi$$ with boundary conditions $$y(r=0)=2$$ ([[Lindblom & Indik 2014|Lindblom_Indik_2014_Spectral_approach_to_the_relativistic_inverse_stellar_structure_problem_II_PhysRevD.89.064003]]). This is so because near $$r=0, \quad H(r)=h_0+h_1r+h_2r^2+O(r^3)$$, the terms linear and lower has to vanish i.e. $$h_0=h_1=0$$. 

 
The dimensionless tidal deformability, $$\Lambda$$ is calculated from $$Y=y(r=R)$$ using Eqn (C1,C2) of [[Lindblom & Indik 2014|Lindblom_Indik_2014_Spectral_approach_to_the_relativistic_inverse_stellar_structure_problem_II_PhysRevD.89.064003]] -- 

$$
\Lambda(C, Y)=\frac{16}{15 \Xi}(1-2 C)^{2}[2+2 C(Y-1)-Y]
$$
where $$\Xi$$ is given by
$$
\begin{aligned}
\Xi(C, Y)=& 4 C^{3}\left[13-11 Y+C(3 Y-2)+2 C^{2}(1+Y)\right] \\
&+3(1-2 C)^{2}[2-Y+2 C(Y-1)] \log (1-2 C) \\
&+2 C[6-3 Y+3 C(5 Y-8)]
\end{aligned}
$$

Dimensional tidal deformability and tidal Love number can be obatined using 
$$
\begin{aligned}
\lambda (g/cm^2/s^2) &= \Lambda \frac{1}{G}\left(\frac{Gm}{c^2}\right)^5 \\
 &= \frac{2k_2}{3}  \frac{R^5}{G}
\end{aligned} \\

\Lambda = \frac{\lambda}{M^5} = \frac{2k_2}{3C^5}
$$

For binary compacr merger with componnent masses and total masses respectively as $$m_1,m_2, M (=m_1+m_2)$$, it is convenient to define effective tidal deformability whose effect comes are highest order in gravitational waveforms -- 
$$
\begin{aligned}
\tilde{\lambda} &= \frac{\left[(11m_2+M)\frac{\lambda_1}{m_1}+(11m_1+M)\frac{\lambda_2}{m_2}  \right]}{26} \\

\tilde{\Lambda} &= \frac{32c^{10}}{M^5G^4} \tilde{\lambda} (g/cm^2/s^2)
\end{aligned}
$$

### Impact of $$\Lambda $$ on gravitational waves from binary compact object with internal structure 

Following [wade et. al. 2014](https://ui.adsabs.harvard.edu/abs/2014PhRvD..89j3012W/abstract)

- The Fisher information matrix (FM), which is only valid in the large signal-to-noise ratio (SNR) limit, to estimate the measurability of tidal effects on the CBC gravitational waveform 

With $$G=c=1$$, equations of two body problem in post-Newtonian formalism is 
$$
\begin{array}{c}{\frac{d \phi}{d t}=\frac{v^{3}}{M}}   \\ & \\   {\frac{d v}{d t}=\frac{d v}{d E} \frac{d E}{d t}=\frac{-L}{E^{\prime}}}\end{array}
$$ 
where $$\phi$$ is binary's orbital phase, $$t$$ is time, the prime represents a derivative with respect to $$v$$, and the requirement for energy balance is $$dE/dt=-L$$. Integrating above equations give 
$$
\begin{aligned} t(v) &=t_{\text { ref }}+\int_{v}^{v_{\text { ref }}} \frac{E^{\prime}(u)}{L(u)} d u \   \\ & \\    \phi(v) &=\phi_{\text { ref }}+\int_{v}^{v_{\text { re }}} \frac{u^{3}}{M} \frac{E^{\prime}(u)}{L(u)} d u \end{aligned}
$$

and CBC waveforms look like -- 
$$
\begin{array}{l}{h_{+}(t) \propto v^{2} \cos 2 \phi} \\ {h_{ \times}(t) \propto v^{2} \sin 2 \phi}\end{array}
$$

#### **Taylor T1**
The tidal corrections enter through the nergy derivative and luminosity 
$$ \begin{aligned} E(v) &=E_{\mathrm{PP}}+\delta E_{\text { tidal }} \\ E^{\prime}(v) &=E_{\mathrm{PP}}^{\prime}+\delta E_{\text { tidal }}^{\prime} \\ L(v)&=L_{\mathrm{PP}}+\delta L_{\text { tidal }} \end{aligned} $$

where $$\delta E_{tidal}, \delta L_{tidal}$$ come from equations below (J. Vines, E. E. Flanagan, and T. Hinderer, Phys. Rev. D 83,084051 (2011).) -- 
$$
\begin{aligned} \delta E_{\text { tidal }}=&-\frac{1}{2} c^{2} M \eta x\left[-\left(\frac{9}{\chi_{1}}-9\right) \frac{c^{10}}{G^{4}} \frac{\lambda_{1}}{M^{5}} x^{5}\right. -\left(\frac{33}{2 \chi_{1}}-\frac{11}{2}+\frac{11}{2} \chi_{1}-\frac{33}{2} \chi_{1}^{2}\right)  \times \frac{c^{10}}{G^{4}} \frac{\lambda_{1}}{M^{5}} x^{6}+(1 \longleftrightarrow 2) ] \\  \\

\delta L_{\text { tidal }}=& \frac{32}{G} \frac{c^{5}}{G} \eta^{2} x^{5}\left[\left(\frac{18}{\chi_{1}}-12\right) \frac{c^{10}}{G^{4}} \frac{\lambda_{1}}{M^{5}} x^{5}\right. -\left(\frac{176}{7 \chi_{1}}+\frac{1803}{28}-\frac{643}{4} \chi_{1}+\frac{155}{2} \chi_{1}^{2}\right)  \times \frac{c^{10}}{G^{4}} \frac{\lambda_{1}}{M^{5}} x^{6}+(1 \longleftrightarrow 2) ] \end{aligned}
$$

#### **Taylor T2**
First, the ratio $$E'=L$$ is expanded about $$v = 0$$ to consistent PN order, then the result is analytically integrated to find $$t(v), \phi(v)$$. Tidal corrections enter through the energy derivative $$E'$$ and the
luminosity $$L$$ and appear at 5 PN and 6 PN order in $$t(v), \phi(v)$$:

This given corrections to the phase and the parameter -- 
$$
\begin{aligned} \delta \phi_{\text { tidal }}(v)=&-\frac{1}{32 \eta x^{5 / 2}}\left[\left(\frac{72}{\chi_{1}}-66\right) \frac{\lambda_{1}}{M^{5}} x^{5}\right.\\ &+\left(\frac{15895}{56 \chi_{1}}-\frac{4595}{56}-\frac{5715}{28} \chi_{1}+\frac{325}{14} \chi_{1}^{2}\right) \frac{\lambda_{1}}{M^{5}} x^{6} \\ &+(1 \longleftrightarrow 2) ] \\

 \delta t_{\mathrm{tidal}}(v)=&-\frac{5 M}{256 \eta x^{4}}\left[\left(\frac{288}{\chi_{1}}-264\right) \frac{\lambda_{1}}{M^{5}} x^{5}\right.\\ &+\left(\frac{3179}{4 \chi_{1}}-\frac{919}{4}-\frac{1143}{2} \chi_{1}+65 \chi_{1}^{2}\right) \frac{\lambda_{1}}{M^{5}} x^{6} \\ &+(1 \longleftrightarrow 2) ] \end{aligned}
$$
Here $$x=v^2=(\pi M f_{GW})^{2/3}$$ is the PN expansion parameter. The tidal corrections add linearly to the point-particle terms:

$$
\begin{aligned} \phi(v) &=\phi_{\mathrm{PP}}(v)+\delta \phi_{\mathrm{tidal}}(v) \\ t(v) &=t_{\mathrm{PP}}(v)+\delta t_{\mathrm{idal}}(v) \end{aligned}
$$

These parametric equations aer then solved numerically to obtain $$\phi(t), v(t)$$. 

#### **Taylor F2**

$$
\tilde{h}\left(f_{\mathrm{gw}}\right)=A\left(f_{\mathrm{gw}}\right) \exp \left[i \psi\left(f_{\mathrm{gw}}\right)\right]
$$
$$
\psi\left(f_{\mathrm{gw}}\right)=2 \pi f_{\mathrm{gw}} t(v)-2 \phi(v)-\pi / 4
$$

Correction in phase due to tidal deformability (for $$m_1 > m_2, \eta=m_1m_2/M^2, $$)

$$ \begin{aligned} \delta \psi_{\text { tidal }}=& \frac{3}{128 \eta x^{5 / 2}}\left[\left(-\frac{39}{2} \tilde{\Lambda}\right) x^{5}\right. +\left(-\frac{3115}{64} \tilde{\Lambda}+\frac{6595}{364} \sqrt{1-4 \eta} \delta \tilde{\Lambda}\right) x^{6} ] \end{aligned} $$ where $$\begin{aligned} \tilde{\Lambda}=& \frac{8}{13}\left[\left(1+7 \eta-31 \eta^{2}\right)\left(\Lambda_{1}+\Lambda_{2}\right)\right. +\sqrt{1-4 \eta}\left(1+9 \eta-11 \eta^{2}\right)\left(\Lambda_{1}-\Lambda_{2}\right) ] \end{aligned}
$$ and 

$$
\begin{aligned} \delta \tilde{\Lambda}=& \frac{1}{2}\left[\sqrt{1-4 \eta}\left(1-\frac{13272}{1319} \eta+\frac{8944}{1319} \eta^{2}\right)\left(\Lambda_{1}+\Lambda_{2}\right)\right. +\left(1-\frac{15910}{1319} \eta+\frac{32850}{1319} \eta^{2}+\frac{3380}{1319} \eta^{3}\right)\left(\Lambda_{1}-\Lambda_{2}\right) ] \end{aligned} $$ 
The dimensionless parameters $$ \Lambda_{1}=G \lambda_{1}\left[c^{2} /\left(G m_{1}\right)\right]^{5}$$ and $$\Lambda_{2}=G \lambda_{2}\left[c^{2} /\left(G m_{2}\right)\right]^{5}$$

#### Books and Reviews:

- {{Stephen-W.-Hawking,_Werner_Israel-Three_Hundred_Years_of_Gravitation-Cambridge_University_Press_(1989).djvu}}: Article by Damour on the general N-body problem in GTR.
- {{Poisson_E.,_Will_C.M._Gravity_Newtonian,_Post-Newtonian,_Relativistic.pdf}}

#### Papers

- {{Binnington_Poisson_Relativistic_theory_of_tidal_Love_numbers_PhysRevD.80.084018}}
- [Hinderer_2008](https://doi.org/10.1086/533487) 
- [Flanagan_Hinderer_2008](https://doi.org/10.1103/PhysRevD.77.021502)
- [Lindblom_Indik_2014_](https://doi.org/10.1103/PhysRevD.89.064003)
- [Favata2014](https://doi.org/10.1103/PhysRevLett.112.101101)
- [Radice+2018](https://doi.org/10.3847/1538-4357/aaf054)
- [Dietrich2019](_all_papers_Refs/2019/Dietrich_Preprint.pdf)

- [Bauswein+2013_Prompt_Merger_Collapse_and_the_Maximum_Mass_of_Neutron_Stars](https://doi.org/10.1103/PhysRevLett.111.131101)



## References

<<bibliography>>


