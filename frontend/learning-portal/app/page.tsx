"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { courseAPI, userAPI, analyticsAPI } from "@/lib/api";

interface DashboardData {
  courses: number;
  users: number;
  views: number;
  enrollments: number;
  completionRate: number;
}

export default function Home() {
  const [data, setData] = useState<DashboardData>({
    courses: 0,
    users: 0,
    views: 0,
    enrollments: 0,
    completionRate: 0,
  });
  const [loading, setLoading] = useState(true);
  const [services, setServices] = useState({
    course: false,
    user: false,
    analytics: false,
  });

  useEffect(() => {
    const fetchAllData = async () => {
      // Vérifier course-service
      try {
        const courses = await courseAPI.getAll();
        setData(prev => ({ ...prev, courses: courses.length || 0 }));
        setServices(prev => ({ ...prev, course: true }));
      } catch (error) {
        console.error("Course service offline");
      }

      // Vérifier user-service
      try {
        const users = await userAPI.getAll();
        setData(prev => ({ ...prev, users: users.users?.length || 0 }));
        setServices(prev => ({ ...prev, user: true }));
      } catch (error) {
        console.error("User service offline");
      }

      // Vérifier analytics-service
      try {
        const analytics = await analyticsAPI.getDashboard();
        setData(prev => ({
          ...prev,
          views: analytics.total_views || 0,
          enrollments: analytics.total_enrollments || 0,
          completionRate: analytics.completion_rate || 0,
        }));
        setServices(prev => ({ ...prev, analytics: true }));
      } catch (error) {
        console.error("Analytics service offline");
      }

      setLoading(false);
    };

    fetchAllData();
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-96">
        <div className="loading-spinner"></div>
      </div>
    );
  }

  return (
    <div className="relative">
      {/* Status des services */}
      <div className="flex gap-2 justify-end mb-6">
        <span className={`px-3 py-1 rounded-full text-xs ${services.course ? 'bg-green-500' : 'bg-red-500'}`}>
          📚 Course: {services.course ? 'OK' : 'OFF'}
        </span>
        <span className={`px-3 py-1 rounded-full text-xs ${services.user ? 'bg-green-500' : 'bg-red-500'}`}>
          👤 User: {services.user ? 'OK' : 'OFF'}
        </span>
        <span className={`px-3 py-1 rounded-full text-xs ${services.analytics ? 'bg-green-500' : 'bg-red-500'}`}>
          📊 Analytics: {services.analytics ? 'OK' : 'OFF'}
        </span>
      </div>

      {/* Hero Section */}
      <div className="text-center mb-12">
        <h1 className="text-5xl font-bold mb-4">
          🎓 Learning{" "}
          <span className="bg-gradient-to-r from-purple-500 to-pink-500 bg-clip-text text-transparent">
            Platform
          </span>
        </h1>
        <p className="text-xl text-gray-600 max-w-2xl mx-auto">
          Plateforme d'apprentissage avec microservices: Course, User, Analytics
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
        <div className="bg-white rounded-xl shadow-md p-6 text-center hover:shadow-lg transition">
          <div className="text-3xl mb-2">📚</div>
          <div className="text-3xl font-bold text-purple-600">{data.courses}</div>
          <div className="text-gray-500">Cours</div>
          <Link href="/courses" className="text-sm text-purple-500 hover:underline">Voir tous →</Link>
        </div>
        <div className="bg-white rounded-xl shadow-md p-6 text-center hover:shadow-lg transition">
          <div className="text-3xl mb-2">👨‍🎓</div>
          <div className="text-3xl font-bold text-purple-600">{data.users}</div>
          <div className="text-gray-500">Utilisateurs</div>
          <Link href="/users" className="text-sm text-purple-500 hover:underline">Voir tous →</Link>
        </div>
        <div className="bg-white rounded-xl shadow-md p-6 text-center hover:shadow-lg transition">
          <div className="text-3xl mb-2">👀</div>
          <div className="text-3xl font-bold text-purple-600">{data.views}</div>
          <div className="text-gray-500">Vues totales</div>
        </div>
        <div className="bg-white rounded-xl shadow-md p-6 text-center hover:shadow-lg transition">
          <div className="text-3xl mb-2">📝</div>
          <div className="text-3xl font-bold text-purple-600">{data.enrollments}</div>
          <div className="text-gray-500">Inscriptions</div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Link href="/courses" className="glass-card p-6 text-center group">
          <div className="text-4xl mb-3 group-hover:scale-110 transition">📚</div>
          <h3 className="text-lg font-semibold mb-2">Gestion des cours</h3>
          <p className="text-gray-600 text-sm">Ajouter, modifier, supprimer des cours</p>
        </Link>
        <Link href="/users" className="glass-card p-6 text-center group">
          <div className="text-4xl mb-3 group-hover:scale-110 transition">👥</div>
          <h3 className="text-lg font-semibold mb-2">Gestion des utilisateurs</h3>
          <p className="text-gray-600 text-sm">Gérer les comptes et inscriptions</p>
        </Link>
        <Link href="/dashboard" className="glass-card p-6 text-center group">
          <div className="text-4xl mb-3 group-hover:scale-110 transition">📊</div>
          <h3 className="text-lg font-semibold mb-2">Tableau de bord</h3>
          <p className="text-gray-600 text-sm">Visualiser les statistiques</p>
        </Link>
      </div>
    </div>
  );
}
