> This is outline of a course on General Theory of Relativity organized by Institute of Advanced Research, Ahmedabad.

<div class="nr">

# [[An Introduction to General Relativity]]

## Grades: 

<<alert info src:"Tuesday and Friday morning, 8 AM">>

| Assignments | 50% |
|---|---|
| Mid-sem exam | 20% |
| End-sem exam | 30% |
| Computational excercises | Python, Mathematica, SAGE, Jupyter notebook |

## Syllabus and references:

### Week-1,2: **Prerequisites**

- Mathematical Methods: 
  - Kreyszig Ch-7,8,9,10; Appendix-A3.4
1. [[Newtonian Gravitation]]
   1. Gravity vs electrostatic force: Weak force but biggest player! 
      - **"How heavy and how small" is what matters!**
   1. Derivation and use of **Poisson's equation**.
   1. Two body problem in Newtonian gravity for the small body moving around massive object. Expressions for $$\frac{dr}{dt}, \frac{d\phi}{dt}$$ (later it will be contrasted with results using relativistic gravity); Bound and unbound systems; Stability of orbits. 
   1. Equations of hydrodynamics and Energy-momentum tensor in classical gravity: 
      - Construction of a star under hydrostatic equillibrium. 
   1. Virial theorem of collection of particles. 

1. [[Special Relativity]]
   1. [Preclass]: Suggestion for scientific explanatory video: https://youtu.be/JmSV8mISWmU : World line of an object.
   1. Using Lorentz transformation to realize and calculate length contraction, time dilation and other special relativistic effects.
   1. Minkowski's idea of 4D spacetime geometry -- world line, events and line interval. Line elements in pseudo-Euclidean geometry.
   1. Spacelike, timelike and null intervals and its invariance as proper time-interval.
   1. Derivation of Lorentz boost in one direction and relation with the nature of hyperbolic geometry.
   1. Writing Lorentz transformation as matrix form.
   1. Principle of least action: writing Lagrangian for relativistic and non-relativistic systems.
      - importance of boundary conditions. 
   1. Statements and examples of **Lorentz Covariance**
   1. Please derive the classical equations of hydrodynamics starting from a more general conservation equation that is of **energy-momentum** tensor ($$T_{\mu\nu}$$) of relativistic flow with the definition of energy-momentum tensor as $$T_{\mu\nu} = (p+\epsilon)u^\mu u^\nu + pg^{\mu\nu} $$ (**Why this form the most general for an ideal fluid?**) Show correspondence with classical notion of energy-momentum tensor i.e. mass density, internal energy density, momentum fluxes <<citep "[[Poisson and Will 2014]]" n>>. 

> Classical Gravity and Special Relativity: Inconsistencies and resolution. 

### **Week-3,4**: Origins of General Relativity

   - [Preclass]: https://youtu.be/P11Txh5C1UI: lectures by Prof. G. Srinivasan.
   1. Using Galilean transformation to obtain transformation of elementary physical quantities such as velocity, acceleration, energy between two inertial reference frames. 
      - **How does equations change in non-inertial reference frames? Do they look same in two different accelerated reference frames?**
 
   1. **Equivalence Principle:** Equality between gravitational and inertial masses. Newton's argument and Einstein's extension as Weak Equivalence Principle. 
      - Meaning of "locally flat". 
   1. Writing line element (distance between two nearby points) in orthogonal systems such as Cartesian system: $$ds^2 = dx^2 + dy^2 + dz^2$$, cylindrical and spherical. Identifying all the components of metric tensor and variation of unit vector along a curve. 
   1. Obtaining the components of metric tensor in cylindrical/spherical coordinates using metric tensor in Cartesian system and a given transformation law between these systems and vice-versa.
   1. Realizing the invariance of line elements in 3D.

1. General Covariance and Einstein's Equations
   1. Galiliean Relativity: Invariance of mass, charge and length and time intervals. Covariance of Physical laws (conservations laws) between inertial reference frames.
   1. [Revisit] Special Relativity: Invariance of speed of light, Covariant form of physical laws for inertial reference frames (**Lorentz Covariance**)
   1. Covariance in general: Need for tensor formulation of physical laws. 
      1. Analysis on Manifolds <<citep "[[Schutz 1985]]" n>>.
   1. Properties of Energy-momentum tensor, $$T_{\mu\nu}$$ from action.
      - Different types of idealized examples -- pressure-less dust, ideal fluid with isotropic pressure, radiation, electromagnetic field. 
      - Conservation law for energy-momentum tensor. 
   1. "Derivation" of Einstein's Field equations: a **historical note:** https://arxiv.org/pdf/1608.05752.pdf 
   1. **Hilbert-Einstein Action:** Using Hamilton's action principle to derive Einstein's equation. 

   1. [Additional Topics]**Setting up coordinate systems for an accelerated observers** 
   1. Derivation of Geodesic equation: 
      - [Preclass]: https://youtu.be/3NnZzRb7L58
   1. [Additional Topics] Uniqueness of Einstein tensor and $$f(R)$$ gravity.

### Week-5,6,7,8:

1. Solutions of EE: 
   - [Preclass]: https://youtu.be/sEDFHMLPaW8 , https://youtu.be/HJlhBPci_Bg 
   1. ; (see [Preclass] https://youtu.be/-UPSiKugRW0); given $$g_{\mu\nu}$$, find $$\Gamma^{\mu\nu}_\lambda, R_{\mu \nu \sigma \lambda}, R_{\mu \nu}, R$$. Complete few examples with pen-paper calculation and then using Mathematica notebooks. 
      1. Invariant quantities constructed from the quantities and their significance in distinguishing physical and unphysical properties of spacetime
      1. Calculate **Kretschmann Scalar**.
   1. Starting with Einstein's equation with unknown constant, $$G^{\mu \nu}=\kappa T^{\mu \nu}$$. In the weak field limit, $$g_{\mu \nu}=\eta _{\mu \nu}+h_{\mu \nu}$$ with $$h_{\mu \nu} << 1$$ and 
      1. [Preclass]: https://youtu.be/JKQMre-bze4  
      1. $$T^{\mu \nu}=[\rho c^2 ,0,0,0]$$ (slowly moving matter with no pressure) and compare with the Newtonian Gravity, $$\nabla ^2 \phi = 4 \pi G \rho$$ to find out the constant, $$\kappa$$.
      1. $$T^{\mu \nu}=[0,0,0,0]$$ (empty space solution `just like light!`): wave solutions. 
   1. Start with the Schwarzschild metric in spherical coordinate system to show that it satisfies Einstein's equation in vaccum.
   1. Schwarszchild solution: 
      1. **methods of finding solutions**: <<citep "[[Chandrasekhar 1983]]" n>>
      1. Physicality of a solution and Coordinate singularity. 
      1. Schwarzschild metric in different coordinates. 

   1. Relativistic Stars <<citep "[[Zeldovich and Novikov 1967]]" n>>
      1. Structure of a neutron star; **TOV equation** and Tidal Deformability.
      1. Problem of equation of state. 
	
   1. Kerr solution
      1. Slowly rotating Stars: approximate treatment in GR.
      1. Ergoregion and dual-horizons. 
      1. Existence of maximum spin. 
   1. Evidence and realization of Schwarzschild and Kerr solution in nature. 

### **Week- 9,10**:

1. Particle Path and Photon path in Schwarzchild and Kerr Geometry:
   1. [Pre-class]: Following <<citep "[[Hartle 2003]]" n>>.
   1. Geodesic equation for particles.
   1. Bending of light <<citep "[[Hartle 2003]]" n>>; Gravitational lensing and applications in astrophysics.
   1. precession of perihelion 
   1. Shapiro delay
   1. Tests of GR and future directions.
      1. Gravitational Wave observations. 
 
### Overview of Relativistic Astrophysics 

1. Blackholes, Neutron Stars and Cosmology
   1. accretion disks
   1. Pulsars
   1. Extreme mass-ratio binary black holes. 
   1. Binary compact mergers
      1. [Additional Topics] Wave solution produced by Post-Newtonian sources; solution as a Green's function given sources. **Lecture by Prof. Bala Iyer, Prof. P. Ajith**.
      1. [Advanced] Analytical and numerical computation of waveforms: Hence, the need for Numerical Relativity which is possible only after we establish a well-posed initial value problem. (more on this later in [[Cauchy Problem in General Relativity]])
	
### **Week- 11,12**:

1. Relativistic Cosmology
   - [Preclass]: https://youtu.be/HJlhBPci_Bg 
   1. Homogeity and Isotropy of cosmos: an observational fact and Copernican principle. 
   1. Form of metric for the universe; **Friedman-Robertson-Walker** Models. 
      1. Constant curvature geoemtries: de Sitter model. 
   1. Hubble Constant and its measurement. 
   1. Cosmological Redshift and Thermal history; temperature of cosmic microwave background radiation. 
   1. Homogeneous non-isotropic cosmologies: Bianchi models. 
 
1. [Advanced] [[Cauchy Problem in General Relativity]]
   1. <<citep "[[Wald 1974]]" n>> for an introduction. 
 

 
 


## References

<<bibliography>>



</div>
