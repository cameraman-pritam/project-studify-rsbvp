export const ndaSyllabus = {
  id: "nda",
  name: "NDA & NA (Defence Services)",
  category: "Defence Academy Entrance",
  description: "UPSC National Defence Academy & Naval Academy Examination syllabus covering Mathematics and General Ability Test (GAT).",
  totalChapters: 54,
  estimatedHours: 640,
  recommendedPace: "4 - 6 hours/day",
  targetScore: "450+ / 900 (Written Cutoff ~360)",
  subjects: [
    {
      id: "nda-maths",
      name: "Mathematics (Paper I - 300 Marks)",
      icon: "Binary",
      color: "emerald",
      chapters: [
        {
          id: "nda-algebra",
          name: "Algebra & Matrices",
          weightage: "25%",
          difficulty: "Medium",
          hoursNeeded: 26,
          prerequisites: [],
          concepts: ["Sets, Venn Diagrams & Relations", "Quadratic Equations & Roots", "Determinants & Inverses", "Binomial Theorem"]
        },
        {
          id: "nda-trig",
          name: "Trigonometry & Heights and Distances",
          weightage: "18%",
          difficulty: "Medium",
          hoursNeeded: 20,
          prerequisites: [],
          concepts: ["Compound Angles & Identities", "Inverse Trigonometric Functions", "Properties of Triangles"]
        },
        {
          id: "nda-calculus",
          name: "Differential & Integral Calculus",
          weightage: "24%",
          difficulty: "Hard",
          hoursNeeded: 32,
          prerequisites: [],
          concepts: ["Standard Derivatives", "Definite Integrals & Areas", "First Order Differential Equations"]
        },
        {
          id: "nda-stats",
          name: "Statistics & Probability",
          weightage: "18%",
          difficulty: "Easy",
          hoursNeeded: 18,
          prerequisites: [],
          concepts: ["Mean, Median, Mode & Variance", "Classical Probability", "Bayes Theorem"]
        }
      ]
    },
    {
      id: "nda-gat",
      name: "General Ability Test (Paper II - 600 Marks)",
      icon: "ShieldAlert",
      color: "teal",
      chapters: [
        {
          id: "nda-english",
          name: "English Grammar, Vocabulary & Comprehension",
          weightage: "33%",
          difficulty: "Easy",
          hoursNeeded: 24,
          prerequisites: [],
          concepts: ["Spotting Errors", "Synonyms & Antonyms", "Idioms & Sentence Rearrangement"]
        },
        {
          id: "nda-physics",
          name: "Physics (Class 10-12 Core)",
          weightage: "20%",
          difficulty: "Medium",
          hoursNeeded: 22,
          prerequisites: [],
          concepts: ["Newton's Laws & Gravitation", "Heat & Simple Thermometry", "Light Mirrors & Current Electricity"]
        },
        {
          id: "nda-gs",
          name: "General Science, Chemistry & Biology",
          weightage: "15%",
          difficulty: "Easy",
          hoursNeeded: 16,
          prerequisites: [],
          concepts: ["Acids, Bases & Salts", "Human Anatomy Fundamentals", "Common Diseases & Nutrition"]
        },
        {
          id: "nda-history-geo",
          name: "History, Freedom Struggle, Geography & Polity",
          weightage: "32%",
          difficulty: "Medium",
          hoursNeeded: 30,
          prerequisites: [],
          concepts: ["Indian Freedom Movement", "Physical Geography & Climate", "Constitution of India & Governance"]
        }
      ]
    }
  ]
}
