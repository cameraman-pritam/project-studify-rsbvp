export const neetSyllabus = {
  id: "neet",
  name: "NEET (UG Medical)",
  category: "Medical Entrance",
  description: "Targeted curriculum for National Eligibility cum Entrance Test covering Biology (Botany & Zoology), Chemistry, and Physics.",
  totalChapters: 79,
  estimatedHours: 850,
  recommendedPace: "6 - 7 hours/day",
  targetScore: "680+ / 720 (Govt Medical College)",
  subjects: [
    {
      id: "neet-biology",
      name: "Biology (Botany & Zoology)",
      icon: "Dna",
      color: "emerald",
      chapters: [
        {
          id: "bio-diversity",
          name: "Diversity in Living World & Taxonomy",
          weightage: "12%",
          difficulty: "Easy",
          hoursNeeded: 20,
          prerequisites: [],
          concepts: ["Five Kingdom Classification", "Plant Kingdom Taxonomy", "Animal Kingdom Phyla Characteristics"]
        },
        {
          id: "bio-cell",
          name: "Cell Structure & Cell Cycle",
          weightage: "10%",
          difficulty: "Medium",
          hoursNeeded: 18,
          prerequisites: [],
          concepts: ["Prokaryotic vs Eukaryotic Organelles", "Mitosis vs Meiosis Stages", "Biomolecules & Enzyme Catalysis"]
        },
        {
          id: "bio-genetics",
          name: "Genetics & Molecular Basis of Inheritance",
          weightage: "18%",
          difficulty: "Hard",
          hoursNeeded: 32,
          prerequisites: ["bio-cell"],
          concepts: [
            "Mendelian Laws & Deviations",
            "DNA Replication, Transcription & Translation",
            "Lac Operon & Gene Regulation",
            "Human Genome Project & DNA Fingerprinting"
          ]
        },
        {
          id: "bio-physiology-human",
          name: "Human Physiology",
          weightage: "20%",
          difficulty: "Medium",
          hoursNeeded: 36,
          prerequisites: ["bio-cell"],
          concepts: [
            "Breathing & Exchange of Gases",
            "Body Fluids & Double Circulation",
            "Excretory Products & Countercurrent Mechanism",
            "Neural Control & Endocrine Regulation"
          ]
        },
        {
          id: "bio-ecology",
          name: "Ecology & Environmental Biology",
          weightage: "14%",
          difficulty: "Easy",
          hoursNeeded: 22,
          prerequisites: ["bio-diversity"],
          concepts: ["Organisms & Populations", "Ecosystem Trophic Pyramids", "Biodiversity Conservation & Hotspots"]
        }
      ]
    },
    {
      id: "neet-physics",
      name: "Physics",
      icon: "Atom",
      color: "teal",
      chapters: [
        {
          id: "nphy-mechanics",
          name: "Mechanics, Solids & Fluids",
          weightage: "16%",
          difficulty: "Hard",
          hoursNeeded: 32,
          prerequisites: [],
          concepts: ["Laws of Motion", "Work Power Energy", "Bernoulli Principle & Surface Tension"]
        },
        {
          id: "nphy-electrodynamics",
          name: "Electrostatics & Current Electricity",
          weightage: "17%",
          difficulty: "Medium",
          hoursNeeded: 30,
          prerequisites: [],
          concepts: ["Coulomb Force & Electric Potential", "Ohm's Law & Kirchhoff's Rules", "Heating Effects & Potentiometer"]
        },
        {
          id: "nphy-modern",
          name: "Modern Physics, Optics & Waves",
          weightage: "15%",
          difficulty: "Medium",
          hoursNeeded: 28,
          prerequisites: [],
          concepts: ["Photoelectric Effect", "Ray Optics & Lenses", "Wave Nature of Light"]
        }
      ]
    },
    {
      id: "neet-chemistry",
      name: "Chemistry",
      icon: "FlaskConical",
      color: "emerald",
      chapters: [
        {
          id: "nchem-inorganic",
          name: "Inorganic Chemistry & Periodic Table",
          weightage: "15%",
          difficulty: "Medium",
          hoursNeeded: 26,
          prerequisites: [],
          concepts: ["Periodic Trends", "Coordination Complexes", "p-Block and d-Block Elements"]
        },
        {
          id: "nchem-organic",
          name: "Organic Compounds & Biomolecules",
          weightage: "17%",
          difficulty: "Hard",
          hoursNeeded: 34,
          prerequisites: [],
          concepts: ["Name Reactions", "Functional Groups", "Polymers & Biomolecules"]
        },
        {
          id: "nchem-physical",
          name: "Solutions, Electrochemistry & Kinetics",
          weightage: "16%",
          difficulty: "Medium",
          hoursNeeded: 28,
          prerequisites: [],
          concepts: ["Colligative Properties", "Nernst Equation", "First-Order Reactions"]
        }
      ]
    }
  ]
}
