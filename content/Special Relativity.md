<div class="nr">

# Special Relativity

Any observer-independent physical phenomena is completely charaterised by 4 real numbers ($$t, x, y, z$$: known as an *event*) with suitably defined coordinate system. We stick to phenomena for which we can measure its position and time coordinates. 

The path of a single particle (localized field or a wavefunction<!--
($$\int_{-\infty}^{+\infty} |\phi(x)|^2 dx <\infty $$ and $$\int_{-L}^{+L} |\phi(x)|^2 dx = \mathcal{E} $$ 
for a finite measurable size, $$L$$ and energy )-->) travelling through spacetime is described by four numbers

A Lorentz invariant interval constructed from $$dx^i$$ (a 4-vector) in spacetime is 
$$
dx^i dx_i=d\tau ^2=(-c\Delta t)^2 +(\Delta x)^2+(\Delta y)^2+(\Delta z)^2
$$
where three different regions of spacetime is defines as $$dx^i dx_i<0$$ (space like), $$dx^i dx_i>0$$ (time like) and $$dx^i dx_i=0$$ (light like).

<<question "

1. We saw in the class that if $$ds^2=0$$ in one reference frame then it is zero in all reference frame due to contancy of speed of light. Prove that this is true for any value of $$ds^2$$. (Refer Landau-Lifshitz for proof). 

">>

This can be used as an axiom replacing Einstein's second axiom of constancy of speed of light.  

## General Lorentz transformation 
$$
\left[\begin{array}{c}
c t^{\prime} \\
x^{\prime} \\
y^{\prime} \\
z^{\prime}
\end{array}\right] = \bf{L} \left[\begin{array}{c}
c t \\
x \\
y \\
z
\end{array}\right]
$$

For two frames travelling with respect to each other along $$x$$-axis -- 
$$
 \bf{L} =\left[\begin{array}{cccc}
\gamma & -\gamma \beta & 0 & 0 \\
-\gamma \beta & \gamma & 0 & 0 \\
0 & 0 & 1 & 0 \\
0 & 0 & 0 & 1
\end{array}\right]
$$

More generally for arbitrary direction of travel, we get -- 
$$
\mathrm{L}=\left[\begin{array}{cccc}
\gamma & -\gamma \beta_{x} & -\gamma \beta_{y} & -\gamma \beta_{z} \\
-\gamma \beta_{x} & 1+(\gamma-1) \frac{\beta_{x}^{2}}{\beta^{2}} & (\gamma-1) \frac{\beta_{x} \beta_{y}}{\beta^{2}} & (\gamma-1) \frac{\beta_{x} \beta_{z}}{\beta^{2}} \\
-\gamma \beta_{y} & (\gamma-1) \frac{\beta_{x} \beta_{y}}{\beta^{2}} & 1+(\gamma-1) \frac{\beta_{y}^{2}}{\beta^{2}} & (\gamma-1) \frac{\beta_{y} \beta_{z}}{\beta^{2}} \\
-\gamma \beta_{z} & (\gamma-1) \frac{\beta_{x} \beta_{z}}{\beta^{2}} & (\gamma-1) \frac{\beta_{z} \beta_{y}}{\beta^{2}} & 1+(\gamma-1) \frac{\beta_{z}^{2}}{\beta^{2}}
\end{array}\right]
$$

## 4-vectors and invariant quantities

To preserve the covariance of equations, it is useful to write equations as linear functional of vectors like $$(ct,x,y,z)$$ (known as **4-vectors**). This makes sure that an equation like 
$$
f^\mu = \alpha A^\mu + \beta B^\mu  \\
\quad \\

\textbf{L} (f^\mu = \alpha A^\mu + \beta B^\mu) \\
\tilde{f}^\mu = \alpha \tilde{A}^\mu + \beta \tilde{B}^\mu
$$
remains **Covariant**. In other words, the relationship between the physical quantities, $$f^\mu, A^\mu, B^\mu$$ remains the same as measured in both reference frames. 
More often we need a relationship between first and/or second differential of a vector field. 

<<question "

1. What kind of equation(s) involving derivatives will remain covariant under Lorentz transformation ?">>

Other 4-vectors comes from demanding Lorentz Invariant kinematical and dynamical quantities such as velocity, acceleration and force. Now, differentiating $$dx^i$$ w.r.t. $$dt$$, we get  $$u^i = \frac{dx^i}{dt} \neq \frac{dx'^i}{dt'}$$ i.e. not Lorentz Invariant. So, we construct a 4-velocity as $$u^i = \frac{dx^i}{d\tau} = (c\gamma,v^i \gamma)$$ which transforms according to Lorentz transformation. Some properties --
$$
 u^i u_i = c^2\\
 p^i = m_0 u^i \\
 p^i p_i = m_0 ^2 c^4 = E^2 -p^2 c^2\\
 \textrm{4-acceleration, } a^i \coloneq \frac{du^i}{d\tau}, u^i a_i = 0 \textrm{  i.e.  } u \perp a \textrm{ in 4-D }
$$

4-force and Mass-energy theorem
$$
G^i \coloneq \frac{dp^i}{d\tau} = m_0 a^i 
$$

<<question "

1. Derive the $$v/c << 1$$ limit of these equations to get back Newtonian expressions for energy and momentum.
1. A particle of rest mass $$m_0$$ is subject to a constant force F (ordinary 3-force). If it starts from rest at the origin (at time, t=0) find its position $$x$$, as a function of time. Using your answer, argue that it is possible to outrun a light ray, if you're given a sufficient headstart, and your feet generate a constant force.
">>

## Electromagnetism 

<<problem "
Perform the Lorentz transformation to the wave equation from coordinates $$(ct,x,y,z) \rightarrow (ct',x',y',z')$$, $$
\nabla^2 \phi = \frac{1}{c^2} \frac{\partial^2 \phi}{\partial t^2}
$$ 
Perform the same transformation to Schrodinger equation, $$
\frac{- \hbar}{2m} \nabla^2 \phi + V \phi = i\hbar \frac{\partial \phi}{\partial t}
$$ where $$V(\vec{r},t)$$ is scalar function. 
">>

### First and second set of Maxwell's eqns:-
$$
F_{ij}=\left[ {\begin{array}{cccc} 0 & \frac{E_x}{c} & \frac{E_y}{c} & \frac{E_z}{c} \\  %EM tensor
-\frac{E_x}{c} & 0 & -B_z & B_y \\
-\frac{E_y}{c} & B_z & 0 & -B_x\\
-\frac{E_z}{c} & -B_y & B_x & 0  \end{array} } \right]\\

$$

For current density, $$J^\mu = (c\rho,\vec{j})$$
$$
\partial _i F_{jk} + \partial_jF_{ki}+\partial_kF_{ij}=0 \\
\partial_\nu F^{\nu\mu} = -\mu_o J^\mu
$$

>> Dot product of two 4-vectors are defined as 
$$
\mathbf{A \cdot B} = A^\mu B^\nu \eta_{\mu\nu}
$$

<<excercise "

1. A particle of rest mass $$m_0$$ is subject to a constant force F (ordinary 3-force). If it starts from rest at the origin (at time, t=0) find its position $$x$$, as a function of time. Using your answer, argue that it is possible to outrun a light ray, if you're given a sufficient headstart, and your feet generate a constant force.
1. A particle with rest mass, $$m$$ and 4-momentum $$\mathbf{p}$$ is examined by an observer with 4-velocity, $$\mathbf{u}$$ 
   1. show that the energy measured by the observer is $$E=-\mathbf{p\cdot u}$$.
   1. What is the 3-momentum and 3-velocity of particle measured by the observer.
1. Write down the equations of motion of a relativistic particle in electromagnetic field using 4-vector formalism. 

">>

<<image-pretty img:"files/site/images/STR_details.png" width:"1524px" align:"center" caption:"([[img|files/site/images/STR_details.png]])Descriptive Graphics -1: Length contraction and time dilation using only Pythagorus theorem and two basic postulates of Special Relativity as described by Einstein in his book //Relativity: The special and general theory//" >> 

### 4-vector for a single photon and a collection of photons

Photon 4-momentum:

> see Box 4.3 (<<citep "[[Poisson and Will 2014]]" n>>) for proper justification of defining such 4-vectors for photons. 
$$
M^\alpha = \frac{h\nu}{c} (1,\vec{n})
$$

Photon propagation 4-vector
$$
K^\alpha = \frac{2\pi\nu}{c}(1,\vec{n})
$$

<<question "

Assume that there are two reference frames, $$K, K'$$ traveling at constant velocity, $$ \vec{v}=v_x \mathbf{e_x} + v_y \mathbf{e_y} + v_z \mathbf{e_z}$$. Single or multiple events will be observed, analysed and compared from both reference frames.

1. Use Lorentz transformation on above 4-vectors for photons to derive relativistic doppler shift as well as relativistic beaming effect?
   1. Relativistic Doppler Shift.
   1. Relativistic Beaming Effect.
      - **In this problem we look at a single traveling photon from two different inertial reference frames.**
 ">>
 
 
 
 <<excercise "

1. Box4.1, [[Hartle 2003]]: Michaelson-Morley Experiment and its improvement by Brillet and Hall in 1978. Explain how the observed relative error on $$\Delta f/f=(1.5 \pm 2.5) \times 10^{-15}$$ against the classical prediction of $$(V_E / c)^2 \approx 10^{-8}$$
1. sec-4.1.7: Relativistic mass-energy theorem as zeroth component of F=ma using 4-vectors. 
1. Write down the equations of motion of a relativistic particle in electromagnetic field using 4-vector formalism.  sec-3.1 MTW. 

">> 

 </div>
