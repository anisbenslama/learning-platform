"use client";

import { useEffect, useState } from "react";
import { courseAPI } from "@/lib/api";

interface Course {
  id: string;
  title: string;
  description: string;
  price: number;
  level: string;
  category: string;
}

export default function CoursesPage() {
  const [courses, setCourses] = useState<Course[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchCourses = async () => {
      try {
        const data = await courseAPI.getAll();
        setCourses(data);
        setError(null);
      } catch (err) {
        setError("Impossible de charger les cours. Vérifiez que course-service est démarré sur le port 8001");
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchCourses();
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="loading-spinner"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-lg">
        <strong>Erreur:</strong> {error}
        <div className="mt-2 text-sm">
          💡 Assurez-vous que course-service est démarré: 
          <code className="block bg-gray-100 p-2 mt-1 rounded">cd services/course-service && docker build -t course-service . && docker run -d -p 8001:8001 course-service</code>
        </div>
      </div>
    );
  }

  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">📚 Catalogue des cours</h1>
      
      {courses.length === 0 ? (
        <div className="text-center py-12 text-gray-500">
          <div className="text-5xl mb-4">📭</div>
          <p>Aucun cours disponible pour le moment</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {courses.map((course) => (
            <div key={course.id} className="bg-white rounded-xl shadow-md overflow-hidden hover:shadow-lg transition">
              <div className="p-6">
                <div className="flex justify-between items-start mb-3">
                  <span className={`text-xs px-2 py-1 rounded-full ${
                    course.level === 'beginner' ? 'bg-green-100 text-green-700' :
                    course.level === 'intermediate' ? 'bg-blue-100 text-blue-700' :
                    'bg-purple-100 text-purple-700'
                  }`}>
                    {course.level === 'beginner' ? '🟢 Débutant' : course.level === 'intermediate' ? '🔵 Intermédiaire' : '🟣 Avancé'}
                  </span>
                  <span className="text-lg font-bold text-purple-600">
                    {course.price === 0 ? 'Gratuit' : `${course.price}€`}
                  </span>
                </div>
                <h3 className="text-xl font-semibold mb-2">{course.title}</h3>
                <p className="text-gray-600 mb-4 line-clamp-2">{course.description}</p>
                <div className="flex justify-between items-center">
                  <span className="text-sm text-gray-500">📁 {course.category || 'Général'}</span>
                  <button className="bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700 transition">
                    Voir le cours
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
