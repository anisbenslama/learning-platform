"use client";

import { useEffect, useState } from "react";
import { analyticsAPI } from "@/lib/api";

interface DashboardData {
  total_users: number;
  total_courses: number;
  total_enrollments: number;
  total_views: number;
  completion_rate: number;
  daily_active_users: number;
  top_courses: { course_id: string; views: number }[];
}

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const result = await analyticsAPI.getDashboard();
        setData(result);
        setError(null);
      } catch (err) {
        setError("Impossible de charger les analytics. Vérifiez que analytics-service est démarré sur le port 8003");
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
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
          💡 Assurez-vous que analytics-service est démarré: 
          <code className="block bg-gray-100 p-2 mt-1 rounded">cd services/analytics-service && docker build -t analytics-service . && docker run -d -p 8003:8003 analytics-service</code>
        </div>
      </div>
    );
  }

  if (!data) return null;

  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">📊 Tableau de bord analytique</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="bg-gradient-to-r from-blue-500 to-blue-600 rounded-xl p-6 text-white">
          <div className="text-3xl mb-2">👨‍🎓</div>
          <div className="text-2xl font-bold">{data.total_users}</div>
          <div className="text-sm opacity-90">Utilisateurs totaux</div>
        </div>
        <div className="bg-gradient-to-r from-purple-500 to-purple-600 rounded-xl p-6 text-white">
          <div className="text-3xl mb-2">📚</div>
          <div className="text-2xl font-bold">{data.total_courses}</div>
          <div className="text-sm opacity-90">Cours disponibles</div>
        </div>
        <div className="bg-gradient-to-r from-green-500 to-green-600 rounded-xl p-6 text-white">
          <div className="text-3xl mb-2">📝</div>
          <div className="text-2xl font-bold">{data.total_enrollments}</div>
          <div className="text-sm opacity-90">Inscriptions</div>
        </div>
        <div className="bg-gradient-to-r from-orange-500 to-orange-600 rounded-xl p-6 text-white">
          <div className="text-3xl mb-2">👀</div>
          <div className="text-2xl font-bold">{data.total_views}</div>
          <div className="text-sm opacity-90">Vues totales</div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl shadow-md p-6">
          <h2 className="text-lg font-semibold mb-4">📈 Taux de complétion</h2>
          <div className="text-4xl font-bold text-green-600">{data.completion_rate}%</div>
          <div className="progress-bar mt-4">
            <div className="progress-fill" style={{ width: `${data.completion_rate}%` }}></div>
          </div>
        </div>
        <div className="bg-white rounded-xl shadow-md p-6">
          <h2 className="text-lg font-semibold mb-4">🟢 Utilisateurs actifs</h2>
          <div className="text-4xl font-bold text-blue-600">{data.daily_active_users}</div>
          <div className="text-gray-500 mt-2">actifs aujourdhui</div>
        </div>
      </div>

      {data.top_courses && data.top_courses.length > 0 && (
        <div className="mt-8 bg-white rounded-xl shadow-md p-6">
          <h2 className="text-lg font-semibold mb-4">🏆 Top cours les plus vus</h2>
          <div className="space-y-3">
            {data.top_courses.map((course, idx) => (
              <div key={idx} className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                <span className="font-medium">Cours {course.course_id?.slice(-8) || `#${idx + 1}`}</span>
                <span className="text-purple-600 font-semibold">{course.views} vues</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
