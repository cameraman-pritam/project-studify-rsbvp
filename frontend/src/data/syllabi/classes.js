export const class10Syllabus = {
  id: "class-10",
  name: "CBSE Class 10 Foundation",
  category: "Board & Foundation",
  description: "Board syllabus covering Science, Mathematics, and English foundational concepts.",
  totalChapters: 32,
  estimatedHours: 420,
  recommendedPace: "3 - 4 hours/day",
  targetScore: "95%+ Board Target",
  subjects: [
    {
      id: "c10-science",
      name: "Science",
      icon: "Atom",
      color: "emerald",
      chapters: [
        {
          id: "c10-chem-reactions",
          name: "Chemical Reactions and Equations",
          weightage: "8%",
          difficulty: "Easy",
          hoursNeeded: 8,
          prerequisites: [],
          concepts: ["Balancing Equations", "Types of Chemical Reactions", "Corrosion and Rancidity"]
        },
        {
          id: "c10-acids",
          name: "Acids, Bases and Salts",
          weightage: "8%",
          difficulty: "Medium",
          hoursNeeded: 10,
          prerequisites: ["c10-chem-reactions"],
          concepts: ["pH Scale and Applications", "Preparation of Sodium Hydroxide, Bleaching Powder, Plaster of Paris"]
        },
        {
          id: "c10-life-proc",
          name: "Life Processes",
          weightage: "12%",
          difficulty: "Medium",
          hoursNeeded: 14,
          prerequisites: [],
          concepts: ["Nutrition in Plants & Animals", "Respiration", "Transportation in Humans", "Excretion in Humans"]
        },
        {
          id: "c10-light",
          name: "Light: Reflection and Refraction",
          weightage: "12%",
          difficulty: "Medium",
          hoursNeeded: 14,
          prerequisites: [],
          concepts: ["Spherical Mirrors & Ray Diagrams", "Lens Formula & Magnification", "Refractive Index & Snell's Law"]
        },
        {
          id: "c10-electricity",
          name: "Electricity & Magnetic Effects",
          weightage: "14%",
          difficulty: "Hard",
          hoursNeeded: 16,
          prerequisites: [],
          concepts: ["Ohm's Law & Resistance Factors", "Series and Parallel Circuits", "Joule's Heating & Magnetic Field Lines"]
        }
      ]
    },
    {
      id: "c10-maths",
      name: "Mathematics",
      icon: "Binary",
      color: "teal",
      chapters: [
        {
          id: "c10-real-nums",
          name: "Real Numbers & Polynomials",
          weightage: "10%",
          difficulty: "Easy",
          hoursNeeded: 10,
          prerequisites: [],
          concepts: ["Fundamental Theorem of Arithmetic", "Zeroes of Polynomials & Quadratic Relations"]
        },
        {
          id: "c10-linear-quad",
          name: "Linear & Quadratic Equations",
          weightage: "15%",
          difficulty: "Medium",
          hoursNeeded: 14,
          prerequisites: ["c10-real-nums"],
          concepts: ["Pair of Linear Equations in Two Variables", "Discriminant & Nature of Roots", "Quadratic Formula"]
        },
        {
          id: "c10-triangles",
          name: "Triangles & Coordinate Geometry",
          weightage: "15%",
          difficulty: "Hard",
          hoursNeeded: 18,
          prerequisites: [],
          concepts: ["Basic Proportionality Theorem (Thales)", "Similarity Criteria", "Section Formula & Distance Formula"]
        },
        {
          id: "c10-trigonometry",
          name: "Introduction to Trigonometry",
          weightage: "12%",
          difficulty: "Hard",
          hoursNeeded: 16,
          prerequisites: [],
          concepts: ["Trigonometric Ratios & Values", "Pythagorean Trigonometric Identities", "Heights and Distances"]
        }
      ]
    }
  ]
}

export const class11Syllabus = {
  id: "class-11",
  name: "CBSE Class 11 Science (PCM/PCB)",
  category: "Senior Secondary",
  description: "Core curriculum bridging high school fundamentals to advanced competitive theory.",
  totalChapters: 48,
  estimatedHours: 680,
  recommendedPace: "4 - 5 hours/day",
  targetScore: "Strong Conceptual Mastery for Competitive Exams",
  subjects: [
    {
      id: "c11-physics",
      name: "Physics",
      icon: "Atom",
      color: "emerald",
      chapters: [
        { id: "c11-units", name: "Units, Dimensions & Errors", weightage: "6%", difficulty: "Easy", hoursNeeded: 8, prerequisites: [], concepts: ["Dimensional Analysis", "Significant Figures", "Propagation of Errors"] },
        { id: "c11-motion", name: "Kinematics in 1D & 2D", weightage: "10%", difficulty: "Medium", hoursNeeded: 16, prerequisites: [], concepts: ["Calculus of Motion", "Vectors & Relative Motion", "Projectiles"] },
        { id: "c11-gravitation", name: "Gravitation & Properties of Bulk Matter", weightage: "12%", difficulty: "Medium", hoursNeeded: 18, prerequisites: [], concepts: ["Kepler's Laws", "Stress-Strain Curve", "Surface Tension & Viscosity"] }
      ]
    },
    {
      id: "c11-chemistry",
      name: "Chemistry",
      icon: "FlaskConical",
      color: "teal",
      chapters: [
        { id: "c11-mole", name: "Some Basic Concepts of Chemistry (Mole Concept)", weightage: "8%", difficulty: "Medium", hoursNeeded: 12, prerequisites: [], concepts: ["Stoichiometry", "Limiting Reagents", "Molarity & Molality"] },
        { id: "c11-periodicity", name: "Classification of Elements & Periodicity", weightage: "8%", difficulty: "Easy", hoursNeeded: 10, prerequisites: [], concepts: ["Electronegativity", "Ionization Enthalpy", "Shielding Effect"] },
        { id: "c11-hydrocarbons", name: "Hydrocarbons & Organic Principles", weightage: "14%", difficulty: "Hard", hoursNeeded: 22, prerequisites: [], concepts: ["Inductive & Resonance Effects", "Alkanes, Alkenes, Alkynes Preparation"] }
      ]
    }
  ]
}

export const class12Syllabus = {
  id: "class-12",
  name: "CBSE Class 12 Science Board",
  category: "Senior Secondary Board",
  description: "Senior secondary curriculum focused on board examination excellence and conceptual depth.",
  totalChapters: 44,
  estimatedHours: 720,
  recommendedPace: "5 - 6 hours/day",
  targetScore: "95%+ Board Aggregate",
  subjects: [
    {
      id: "c12-physics",
      name: "Physics",
      icon: "Atom",
      color: "emerald",
      chapters: [
        { id: "c12-charges", name: "Electric Charges and Fields", weightage: "10%", difficulty: "Medium", hoursNeeded: 16, prerequisites: [], concepts: ["Gauss Law", "Coulomb's Law", "Electric Dipole in Uniform Field"] },
        { id: "c12-current", name: "Current Electricity & Circuits", weightage: "10%", difficulty: "Medium", hoursNeeded: 14, prerequisites: [], concepts: ["Kirchhoff's Rules", "Wheatstone Bridge", "Temperature Dependence of Resistance"] },
        { id: "c12-optics", name: "Ray and Wave Optics", weightage: "14%", difficulty: "Hard", hoursNeeded: 24, prerequisites: [], concepts: ["Wavefronts & Huygens Principle", "Interference & Diffraction", "Prism Formula"] }
      ]
    },
    {
      id: "c12-chemistry",
      name: "Chemistry",
      icon: "FlaskConical",
      color: "teal",
      chapters: [
        { id: "c12-solutions", name: "Solutions & Colligative Properties", weightage: "8%", difficulty: "Medium", hoursNeeded: 12, prerequisites: [], concepts: ["Raoult's Law", "Osmotic Pressure", "Van't Hoff Factor"] },
        { id: "c12-kinetics", name: "Chemical Kinetics", weightage: "8%", difficulty: "Medium", hoursNeeded: 12, prerequisites: [], concepts: ["Integrated Rate Equations", "Half-life of First Order", "Collision Theory"] },
        { id: "c12-haloalkanes", name: "Haloalkanes and Haloarenes", weightage: "10%", difficulty: "Hard", hoursNeeded: 16, prerequisites: [], concepts: ["SN1 vs SN2 Mechanisms", "Stereochemical Aspects", "Grignard Reactions"] }
      ]
    }
  ]
}
