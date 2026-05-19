// lib/api.ts - Version corrigée

// Données mockées
const mockCourses = [
  {
    id: "1",
    title: "Introduction à Next.js",
    description: "Apprenez les bases de Next.js et créez des applications performantes",
    price: 0,
    level: "beginner",
    category: "web",
    instructor_id: "user_001",
    created_at: new Date().toISOString()
  },
  {
    id: "2",
    title: "Docker pour les Débutants",
    description: "Maîtrisez Docker et la containerisation",
    price: 49.99,
    level: "beginner",
    category: "devops",
    instructor_id: "user_002",
    created_at: new Date().toISOString()
  },
  {
    id: "3",
    title: "React Avancé",
    description: "Devenez expert React avec les hooks et le state management",
    price: 79.99,
    level: "advanced",
    category: "web",
    instructor_id: "user_001",
    created_at: new Date().toISOString()
  },
  {
    id: "4",
    title: "Python pour la Data Science",
    description: "Apprenez Python et ses librairies pour l'analyse de données",
    price: 89.99,
    level: "intermediate",
    category: "data",
    instructor_id: "user_003",
    created_at: new Date().toISOString()
  },
  {
    id: "5",
    title: "Kubernetes en Production",
    description: "Déployez et gérez vos applications avec Kubernetes",
    price: 99.99,
    level: "advanced",
    category: "devops",
    instructor_id: "user_002",
    created_at: new Date().toISOString()
  }
];

const mockUsers = [
  { id: "1", name: "Admin User", email: "admin@example.com", role: "admin", isActive: true, createdAt: new Date().toISOString() },
  { id: "2", name: "John Doe", email: "john@example.com", role: "student", isActive: true, createdAt: new Date().toISOString() },
  { id: "3", name: "Jane Smith", email: "jane@example.com", role: "instructor", isActive: true, createdAt: new Date().toISOString() }
];

const mockAnalytics = {
  total_users: 1250,
  total_courses: 25,
  total_enrollments: 3450,
  total_views: 12750,
  completion_rate: 68.5,
  daily_active_users: 342,
  top_courses: [
    { course_id: "1", views: 2450, title: "Introduction à Next.js" },
    { course_id: "2", views: 1890, title: "Docker pour les Débutants" },
    { course_id: "3", views: 1560, title: "React Avancé" }
  ]
};

// Course API
export const courseAPI = {
  getAll: async () => {
    return new Promise((resolve) => {
      setTimeout(() => resolve([...mockCourses]), 100);
    });
  },
  getById: async (id: string) => {
    return new Promise((resolve) => {
      const course = mockCourses.find(c => c.id === id);
      setTimeout(() => resolve(course), 100);
    });
  },
  create: async (data: any) => {
    return new Promise((resolve) => {
      const newCourse = { 
        ...data, 
        id: String(mockCourses.length + 1), 
        created_at: new Date().toISOString() 
      };
      mockCourses.push(newCourse);
      setTimeout(() => resolve(newCourse), 100);
    });
  },
  update: async (id: string, data: any) => {
    return new Promise((resolve, reject) => {
      const index = mockCourses.findIndex(c => c.id === id);
      if (index !== -1) {
        mockCourses[index] = { ...mockCourses[index], ...data, updated_at: new Date().toISOString() };
        setTimeout(() => resolve(mockCourses[index]), 100);
      } else {
        reject(new Error("Course not found"));
      }
    });
  },
  delete: async (id: string) => {
    return new Promise((resolve, reject) => {
      const index = mockCourses.findIndex(c => c.id === id);
      if (index !== -1) {
        mockCourses.splice(index, 1);
        setTimeout(() => resolve({ success: true }), 100);
      } else {
        reject(new Error("Course not found"));
      }
    });
  }
};

// User API
export const userAPI = {
  getAll: async () => {
    return new Promise((resolve) => {
      setTimeout(() => resolve({ users: [...mockUsers] }), 100);
    });
  },
  getById: async (id: string) => {
    return new Promise((resolve) => {
      const user = mockUsers.find(u => u.id === id);
      setTimeout(() => resolve(user), 100);
    });
  },
  login: async (data: any) => {
    return new Promise((resolve, reject) => {
      const user = mockUsers.find(u => u.email === data.email);
      if (user && data.password === "password") {
        setTimeout(() => resolve({ token: "mock-token-12345", user: { ...user } }), 100);
      } else {
        setTimeout(() => reject(new Error("Email ou mot de passe incorrect")), 100);
      }
    });
  },
  register: async (data: any) => {
    return new Promise((resolve) => {
      const newUser = { 
        id: String(mockUsers.length + 1),
        name: data.name,
        email: data.email,
        role: "student",
        isActive: true,
        createdAt: new Date().toISOString()
      };
      mockUsers.push(newUser);
      setTimeout(() => resolve({ token: "mock-token-12345", user: { ...newUser } }), 100);
    });
  },
  update: async (id: string, data: any) => {
    return new Promise((resolve, reject) => {
      const index = mockUsers.findIndex(u => u.id === id);
      if (index !== -1) {
        mockUsers[index] = { ...mockUsers[index], ...data, updatedAt: new Date().toISOString() };
        setTimeout(() => resolve(mockUsers[index]), 100);
      } else {
        reject(new Error("User not found"));
      }
    });
  }
};

// Analytics API
export const analyticsAPI = {
  getDashboard: async () => {
    return new Promise((resolve) => {
      setTimeout(() => resolve({ ...mockAnalytics }), 100);
    });
  },
  getCourseAnalytics: async (courseId: string) => {
    return new Promise((resolve) => {
      const courseStats = {
        course_id: courseId,
        total_views: Math.floor(Math.random() * 1000),
        total_enrollments: Math.floor(Math.random() * 200),
        completion_rate: Math.random() * 100,
        daily_views: [
          { date: "2024-01-01", count: 45 },
          { date: "2024-01-02", count: 67 },
          { date: "2024-01-03", count: 89 }
        ]
      };
      setTimeout(() => resolve(courseStats), 100);
    });
  },
  trackView: async (data: any) => {
    console.log("📊 Tracked view:", data);
    return new Promise((resolve) => {
      setTimeout(() => resolve({ success: true }), 100);
    });
  },
  trackActivity: async (data: any) => {
    console.log("📈 Tracked activity:", data);
    return new Promise((resolve) => {
      setTimeout(() => resolve({ success: true }), 100);
    });
  }
};

// Export par défaut pour compatibility
export default {
  courseAPI,
  userAPI,
  analyticsAPI
};
