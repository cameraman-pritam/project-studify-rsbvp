export const jeeSyllabus = {
  id: "jee",
  name: "JEE (Main & Advanced)",
  category: "Engineering Entrance",
  description: "Comprehensive joint entrance syllabus covering Advanced Physics, Chemistry, and Mathematics with DAG-linked foundational prerequisites.",
  totalChapters: 68,
  estimatedHours: 920,
  recommendedPace: "6 - 8 hours/day",
  targetScore: "260+ / 300 (Main) | Top 1500 (Advanced)",
  subjects: [
    {
      id: "jee-physics",
      name: "Physics",
      icon: "Atom",
      color: "emerald",
      chapters: [
        {
          id: "phy-kinematics",
          name: "Kinematics & Vectors",
          weightage: "6%",
          difficulty: "Medium",
          hoursNeeded: 18,
          prerequisites: [],
          concepts: [
            "Vectors & Resolution",
            "1D Motion & Calculus Methods",
            "Projectile Motion on Incline",
            "Relative Velocity in 2D"
          ],
          bktSkillId: "skill_vec_kin"
        },
        {
          id: "phy-nlm",
          name: "Laws of Motion & Friction",
          weightage: "7%",
          difficulty: "Hard",
          hoursNeeded: 22,
          prerequisites: ["phy-kinematics"],
          concepts: [
            "Free Body Diagrams & Pseudo Forces",
            "Constrained Motion & Pulley Systems",
            "Friction: Static vs Kinetic",
            "Circular Dynamics & Banking of Tracks"
          ],
          bktSkillId: "skill_nlm"
        },
        {
          id: "phy-wpe",
          name: "Work, Energy & Power",
          weightage: "6%",
          difficulty: "Medium",
          hoursNeeded: 16,
          prerequisites: ["phy-nlm"],
          concepts: [
            "Work-Energy Theorem",
            "Conservative vs Non-conservative forces",
            "Potential Energy Curves",
            "Collisions: Elastic & Inelastic 1D/2D"
          ],
          bktSkillId: "skill_wpe"
        },
        {
          id: "phy-rotation",
          name: "Rotational Dynamics & COM",
          weightage: "10%",
          difficulty: "Hard",
          hoursNeeded: 28,
          prerequisites: ["phy-wpe", "phy-nlm"],
          concepts: [
            "Centre of Mass of Continuous Bodies",
            "Moment of Inertia Theorems",
            "Torque & Angular Momentum Conservation",
            "Rolling Without Slipping & Gyroscopic Precession"
          ],
          bktSkillId: "skill_rot"
        },
        {
          id: "phy-gravitation",
          name: "Gravitation & Keplers Laws",
          weightage: "5%",
          difficulty: "Easy",
          hoursNeeded: 12,
          prerequisites: ["phy-wpe"],
          concepts: [
            "Gravitational Field & Potential",
            "Escape Velocity & Orbital Dynamics",
            "Kepler's Empirical Laws"
          ],
          bktSkillId: "skill_grav"
        },
        {
          id: "phy-thermo",
          name: "Thermodynamics & KTG",
          weightage: "9%",
          difficulty: "Medium",
          hoursNeeded: 24,
          prerequisites: [],
          concepts: [
            "Zeroth & First Law",
            "Indicator Diagrams (P-V Curves)",
            "Carnot Cycle & Efficiency",
            "Degrees of Freedom & Equipartition of Energy"
          ],
          bktSkillId: "skill_thermo"
        },
        {
          id: "phy-electrostats",
          name: "Electrostatics & Gauss Law",
          weightage: "9%",
          difficulty: "Hard",
          hoursNeeded: 26,
          prerequisites: ["phy-kinematics", "phy-wpe"],
          concepts: [
            "Coulomb's Law & Principle of Superposition",
            "Electric Dipole & Quadrupole Fields",
            "Gauss Flux Theorem & Applications",
            "Capacitance & Dielectric Polarisation"
          ],
          bktSkillId: "skill_elec"
        },
        {
          id: "phy-magnetism",
          name: "Magnetic Effects & EMI",
          weightage: "10%",
          difficulty: "Hard",
          hoursNeeded: 26,
          prerequisites: ["phy-electrostats"],
          concepts: [
            "Biot-Savart & Ampere Circuital Law",
            "Lorentz Force & Cyclotron Motion",
            "Faraday-Lenz Induction & Inductance",
            "Alternating Current & LCR Resonance"
          ],
          bktSkillId: "skill_emi"
        },
        {
          id: "phy-optics",
          name: "Ray & Wave Optics",
          weightage: "9%",
          difficulty: "Medium",
          hoursNeeded: 22,
          prerequisites: [],
          concepts: [
            "Refraction & Thin Lens Formula",
            "Optical Instruments & Aberration",
            "Huygens Principle & Interference",
            "Young's Double Slit & Diffraction"
          ],
          bktSkillId: "skill_optics"
        },
        {
          id: "phy-modern",
          name: "Modern Physics & Nuclear",
          weightage: "11%",
          difficulty: "Medium",
          hoursNeeded: 20,
          prerequisites: ["phy-electrostats"],
          concepts: [
            "Photoelectric Effect & Einstein Equation",
            "Bohr Model & de Broglie Wavelength",
            "Radioactive Decay Law & Binding Energy",
            "Semiconductor Diodes & Logic Gates"
          ],
          bktSkillId: "skill_modern"
        }
      ]
    },
    {
      id: "jee-chemistry",
      name: "Chemistry",
      icon: "FlaskConical",
      color: "teal",
      chapters: [
        {
          id: "chem-atomic",
          name: "Atomic Structure & Quantum Numbers",
          weightage: "6%",
          difficulty: "Medium",
          hoursNeeded: 14,
          prerequisites: [],
          concepts: [
            "Bohr Postulates & Hydrogen Spectrum",
            "Quantum Mechanical Model & Wavefunctions",
            "Electronic Configuration Principles (Aufbau, Hund, Pauli)"
          ],
          bktSkillId: "skill_atom"
        },
        {
          id: "chem-bonding",
          name: "Chemical Bonding & Molecular Structure",
          weightage: "9%",
          difficulty: "Hard",
          hoursNeeded: 24,
          prerequisites: ["chem-atomic"],
          concepts: [
            "VSEPR Theory & Hybridisation",
            "Molecular Orbital Theory (MOT)",
            "Dipole Moments & Hydrogen Bonding"
          ],
          bktSkillId: "skill_bond"
        },
        {
          id: "chem-equilibrium",
          name: "Chemical & Ionic Equilibrium",
          weightage: "8%",
          difficulty: "Hard",
          hoursNeeded: 22,
          prerequisites: [],
          concepts: [
            "Law of Mass Action & Le Chatelier's Principle",
            "Ostwald Dilution Law & pH Calculation",
            "Buffer Solutions & Salt Hydrolysis",
            "Solubility Product (Ksp) & Common Ion Effect"
          ],
          bktSkillId: "skill_equil"
        },
        {
          id: "chem-organic-goc",
          name: "General Organic Chemistry (GOC)",
          weightage: "10%",
          difficulty: "Hard",
          hoursNeeded: 26,
          prerequisites: ["chem-bonding"],
          concepts: [
            "Inductive, Resonance & Hyperconjugation",
            "Aromaticity & Huckel Rule",
            "Reaction Intermediates (Carbocations, Free Radicals)",
            "Optical & Geometrical Isomerism"
          ],
          bktSkillId: "skill_goc"
        },
        {
          id: "chem-hydrocarbons",
          name: "Hydrocarbons & Alkyl Halides",
          weightage: "9%",
          difficulty: "Medium",
          hoursNeeded: 20,
          prerequisites: ["chem-organic-goc"],
          concepts: [
            "Electrophilic Addition to Alkenes/Alkynes",
            "SN1, SN2, E1, E2 Reaction Mechanisms",
            "Organometallic Reagents (Grignard Reagents)"
          ],
          bktSkillId: "skill_hydro"
        },
        {
          id: "chem-coordination",
          name: "Coordination Compounds & d-Block",
          weightage: "8%",
          difficulty: "Medium",
          hoursNeeded: 18,
          prerequisites: ["chem-bonding"],
          concepts: [
            "Werner Theory & IUPAC Nomenclature",
            "Crystal Field Theory (CFT) & Splitting",
            "Isomerism in Complexes & Magnetic Moments"
          ],
          bktSkillId: "skill_coord"
        },
        {
          id: "chem-thermo",
          name: "Thermodynamics & Chemical Kinetics",
          weightage: "9%",
          difficulty: "Hard",
          hoursNeeded: 22,
          prerequisites: [],
          concepts: [
            "Enthalpy, Entropy & Gibbs Free Energy",
            "Rate Law, Order & Molecularity",
            "Arrhenius Equation & Activation Energy"
          ],
          bktSkillId: "skill_chem_thermo"
        }
      ]
    },
    {
      id: "jee-maths",
      name: "Mathematics",
      icon: "Binary",
      color: "emerald",
      chapters: [
        {
          id: "math-calculus-diff",
          name: "Differential Calculus & Limits",
          weightage: "12%",
          difficulty: "Hard",
          hoursNeeded: 32,
          prerequisites: [],
          concepts: [
            "Functions, Domain & Range",
            "Limits, Continuity & Differentiability",
            "Derivatives as Rate Measure & Tangents/Normals",
            "Monotonicity, Maxima & Minima"
          ],
          bktSkillId: "skill_diff_calc"
        },
        {
          id: "math-calculus-int",
          name: "Integral Calculus & Differential Equations",
          weightage: "13%",
          difficulty: "Hard",
          hoursNeeded: 34,
          prerequisites: ["math-calculus-diff"],
          concepts: [
            "Standard Indefinite Integrals & Substitutions",
            "Definite Integrals & Newton-Leibniz Formula",
            "Area Under Curves",
            "First Order Differential Equations & Integrating Factor"
          ],
          bktSkillId: "skill_int_calc"
        },
        {
          id: "math-coordinate",
          name: "Coordinate Geometry (Conics)",
          weightage: "11%",
          difficulty: "Medium",
          hoursNeeded: 28,
          prerequisites: [],
          concepts: [
            "Straight Lines & Pair of Lines",
            "Circles: Tangents, Normals & Family of Circles",
            "Parabola, Ellipse & Hyperbola Standard Equations",
            "Director Circle & Focal Properties"
          ],
          bktSkillId: "skill_conics"
        },
        {
          id: "math-algebra-pnc",
          name: "Permutations, Combinations & Probability",
          weightage: "9%",
          difficulty: "Hard",
          hoursNeeded: 24,
          prerequisites: [],
          concepts: [
            "Fundamental Principles of Counting",
            "Circular Permutations & Multinomial Theorem",
            "Conditional Probability & Bayes Theorem",
            "Binomial Distribution"
          ],
          bktSkillId: "skill_prob"
        },
        {
          id: "math-vectors-3d",
          name: "Vectors & 3D Geometry",
          weightage: "10%",
          difficulty: "Medium",
          hoursNeeded: 22,
          prerequisites: [],
          concepts: [
            "Scalar & Vector Triple Products",
            "Lines in 3D: Shortest Distance & Coplanarity",
            "Planes & Distance Formulas"
          ],
          bktSkillId: "skill_vec3d"
        },
        {
          id: "math-matrices",
          name: "Matrices, Determinants & Complex Numbers",
          weightage: "9%",
          difficulty: "Medium",
          hoursNeeded: 20,
          prerequisites: [],
          concepts: [
            "Properties of Determinants & Cramer's Rule",
            "Adjoint & Inverse of Matrices",
            "Algebra of Complex Numbers & De Moivre Theorem",
            "Geometry of Complex Numbers & Roots of Unity"
          ],
          bktSkillId: "skill_matrices"
        }
      ]
    }
  ]
}
