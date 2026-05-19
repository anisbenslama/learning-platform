"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { courseAPI } from "@/lib/api";

interface Course {
  id: string;
  title: string;
  description: string;
  price: number;
  level: string;
  category: string;
  instructor_id: string;
  created_at: string;
}

export default function CourseDetailPage() {
  const params = useParams();
  const router = useRouter();
  const courseId = params.id as string;

  const [course, setCourse] = useState<Course | null>(null);
  const [loading, setLoading] = useState(true);
  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState({
    title: "",
    description: "",
    price: 0,
    level: "",
    category: "",
  });
  const [saving, setSaving] = useState(false);

  // Charger les détails du cours
  useEffect(() => {
    const fetchCourse = async () => {
      try {
        const data = await courseAPI.getById(courseId);
        setCourse(data);
        setFormData({
          title: data.title,
          description: data.description,
          price: data.price,
          level: data.level,
          category: data.category || "",
        });
      } catch (error) {
        console.error("Erreur:", error);
      } finally {
        setLoading(false);
      }
    };

    if (courseId) {
      fetchCourse();
    }
  }, [courseId]);

  // Sauvegarder les modifications
  const handleSave = async () => {
    setSaving(true);
    try {
      await courseAPI.update(courseId, formData);
      // Mettre à jour l'affichage
      setCourse((prev) => ({
        ...prev!,
        ...formData,
      }));
      setIsEditing(false);
      alert("✅ Cours modifié avec succès !");
    } catch (error) {
      console.error("Erreur lors de la sauvegarde:", error);
      alert("❌ Erreur lors de la modification");
    } finally {
      setSaving(false);
    }
  };

  // Supprimer le cours
  const handleDelete = async () => {
    if (confirm("⚠️ Êtes-vous sûr de vouloir supprimer ce cours ?")) {
      try {
        await courseAPI.delete(courseId);
        alert("✅ Cours supprimé avec succès !");
        router.push("/courses");
      } catch (error) {
        console.error("Erreur lors de la suppression:", error);
        alert("❌ Erreur lors de la suppression");
      }
    }
  };

  const levelLabels: Record<string, string> = {
    beginner: "🟢 Débutant",
    intermediate: "🔵 Intermédiaire",
    advanced: "🟣 Avancé",
  };

  const levelColors: Record<string, string> = {
    beginner: "bg-green-100 text-green-700",
    intermediate: "bg-blue-100 text-blue-700",
    advanced: "bg-purple-100 text-purple-700",
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="loading-spinner"></div>
      </div>
    );
  }

  if (!course) {
    return (
      <div className="text-center py-12">
        <div className="text-5xl mb-4">📭</div>
        <h2 className="text-2xl font-semibold mb-2">Cours non trouvé</h2>
        <button
          onClick={() => router.push("/courses")}
          className="mt-4 bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700"
        >
          Retour à la liste
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto">
      {/* Bouton retour */}
      <button
        onClick={() => router.push("/courses")}
        className="mb-6 text-purple-600 hover:underline flex items-center gap-2"
      >
        ← Retour à la liste des cours
      </button>

      {/* Mode édition */}
      {isEditing ? (
        <div className="bg-white rounded-xl shadow-md p-8">
          <h1 className="text-2xl font-bold mb-6">✏️ Modifier le cours</h1>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Titre *
              </label>
              <input
                type="text"
                value={formData.title}
                onChange={(e) =>
                  setFormData({ ...formData, title: e.target.value })
                }
                className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Description *
              </label>
              <textarea
                rows={5}
                value={formData.description}
                onChange={(e) =>
                  setFormData({ ...formData, description: e.target.value })
                }
                className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Prix (€)
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={formData.price}
                  onChange={(e) =>
                    setFormData({ ...formData, price: parseFloat(e.target.value) })
                  }
                  className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Niveau
                </label>
                <select
                  value={formData.level}
                  onChange={(e) =>
                    setFormData({ ...formData, level: e.target.value })
                  }
                  className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
                >
                  <option value="beginner">Débutant</option>
                  <option value="intermediate">Intermédiaire</option>
                  <option value="advanced">Avancé</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Catégorie
                </label>
                <input
                  type="text"
                  value={formData.category}
                  onChange={(e) =>
                    setFormData({ ...formData, category: e.target.value })
                  }
                  placeholder="ex: web, devops, data..."
                  className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
                />
              </div>
            </div>

            <div className="flex gap-3 pt-4">
              <button
                onClick={handleSave}
                disabled={saving}
                className="bg-green-600 text-white px-6 py-2 rounded-lg hover:bg-green-700 disabled:opacity-50"
              >
                {saving ? "💾 Sauvegarde..." : "💾 Sauvegarder"}
              </button>
              <button
                onClick={() => setIsEditing(false)}
                className="bg-gray-300 text-gray-700 px-6 py-2 rounded-lg hover:bg-gray-400"
              >
                Annuler
              </button>
            </div>
          </div>
        </div>
      ) : (
        /* Mode visualisation */
        <div className="bg-white rounded-xl shadow-md overflow-hidden">
          {/* Header avec gradient */}
          <div className="bg-gradient-to-r from-purple-600 to-pink-600 p-8 text-white">
            <div className="flex justify-between items-start">
              <div>
                <span
                  className={`inline-block px-3 py-1 rounded-full text-sm mb-4 ${levelColors[course.level]}`}
                >
                  {levelLabels[course.level]}
                </span>
                <h1 className="text-3xl font-bold">{course.title}</h1>
                <p className="text-purple-100 mt-2">
                  Catégorie: {course.category || "Non catégorisé"}
                </p>
              </div>
              <div className="text-right">
                <div className="text-3xl font-bold">
                  {course.price === 0 ? "Gratuit" : `${course.price}€`}
                </div>
              </div>
            </div>
          </div>

          {/* Contenu */}
          <div className="p-8">
            <div className="mb-8">
              <h2 className="text-xl font-semibold mb-3">📖 Description</h2>
              <p className="text-gray-700 leading-relaxed">
                {course.description}
              </p>
            </div>

            <div className="grid grid-cols-2 gap-4 mb-8">
              <div className="bg-gray-50 p-4 rounded-lg">
                <div className="text-sm text-gray-500">Niveau</div>
                <div className="font-semibold">{levelLabels[course.level]}</div>
              </div>
              <div className="bg-gray-50 p-4 rounded-lg">
                <div className="text-sm text-gray-500">Créé le</div>
                <div className="font-semibold">
                  {new Date(course.created_at).toLocaleDateString()}
                </div>
              </div>
            </div>

            {/* Actions */}
            <div className="flex gap-3 pt-4 border-t">
              <button
                onClick={() => setIsEditing(true)}
                className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition"
              >
                ✏️ Modifier
              </button>
              <button
                onClick={handleDelete}
                className="bg-red-600 text-white px-6 py-2 rounded-lg hover:bg-red-700 transition"
              >
                🗑️ Supprimer
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

