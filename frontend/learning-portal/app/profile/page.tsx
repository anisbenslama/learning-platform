"use client";

import { useState } from "react";
import { userAPI } from "@/lib/api";

export default function ProfilePage() {
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({
    name: "",
    email: "",
    password: "",
  });
  const [message, setMessage] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (isLogin) {
        const result = await userAPI.login({
          email: formData.email,
          password: formData.password,
        });
        setMessage(`✅ Connecté: ${result.user?.name}`);
        localStorage.setItem("token", result.token);
      } else {
        const result = await userAPI.register({
          name: formData.name,
          email: formData.email,
          password: formData.password,
        });
        setMessage(`✅ Inscrit: ${result.user?.name}`);
      }
    } catch (error) {
      setMessage("❌ Erreur, vérifiez vos informations");
    }
  };

  return (
    <div className="max-w-md mx-auto">
      <div className="bg-white rounded-xl shadow-md p-8">
        <div className="text-center mb-6">
          <div className="text-4xl mb-2">👤</div>
          <h1 className="text-2xl font-bold">{isLogin ? "Connexion" : "Inscription"}</h1>
        </div>

        <form onSubmit={handleSubmit}>
          {!isLogin && (
            <div className="mb-4">
              <label className="block text-gray-700 mb-2">Nom</label>
              <input
                type="text"
                className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:border-purple-500"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                required={!isLogin}
              />
            </div>
          )}
          <div className="mb-4">
            <label className="block text-gray-700 mb-2">Email</label>
            <input
              type="email"
              className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:border-purple-500"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              required
            />
          </div>
          <div className="mb-6">
            <label className="block text-gray-700 mb-2">Mot de passe</label>
            <input
              type="password"
              className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:border-purple-500"
              value={formData.password}
              onChange={(e) => setFormData({ ...formData, password: e.target.value })}
              required
            />
          </div>
          <button type="submit" className="w-full bg-purple-600 text-white py-2 rounded-lg hover:bg-purple-700">
            {isLogin ? "Se connecter" : "S'inscrire"}
          </button>
        </form>

        <button
          onClick={() => setIsLogin(!isLogin)}
          className="w-full mt-4 text-center text-purple-600 hover:underline"
        >
          {isLogin ? "Créer un compte" : "Déjà inscrit ? Se connecter"}
        </button>

        {message && (
          <div className="mt-4 p-3 bg-gray-100 rounded-lg text-center text-sm">
            {message}
          </div>
        )}
      </div>

      {/* Service Status */}
      <div className="mt-6 text-center text-sm text-gray-500">
        <p>💡 Pour tester inscription, assurez-vous que user-service est démarré sur le port 8002</p>
      </div>
    </div>
  );
}
