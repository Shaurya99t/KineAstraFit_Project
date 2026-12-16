import { useState } from "react";
import { Sparkles, CheckCircle2 } from "lucide-react";
import { updateProfile } from "../services/api";

export default function OnboardingBanner({ profile, onComplete }) {
  const [goal, setGoal] = useState(profile?.goal || "Fat Loss");
  const [weight, setWeight] = useState(profile?.weight || 70);
  const [height, setHeight] = useState(profile?.height || 170);
  const [age, setAge] = useState(profile?.age || 25);
  const [diet, setDiet] = useState(profile?.diet || "Vegetarian");
  const [saving, setSaving] = useState(false);

  if (profile?.weight && profile?.goal) {
    return null;
  }

  async function handleSave(e) {
    e.preventDefault();
    setSaving(true);
    try {
      const res = await updateProfile({
        goal,
        weight: Number(weight),
        height: Number(height),
        age: Number(age),
        diet,
      });
      onComplete(res.data);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="glass-card mb-6 rounded-[24px] border border-emerald-500/30 p-5">
      <div className="mb-3 flex items-center gap-2 text-emerald-400">
        <Sparkles className="h-5 w-5" />
        <h2 className="text-base font-semibold">Quick Setup — Personalize Your Plan</h2>
      </div>
      <form onSubmit={handleSave} className="grid grid-cols-2 gap-3 sm:grid-cols-6">
        <select
          value={goal}
          onChange={(e) => setGoal(e.target.value)}
          className="rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-sm"
        >
          <option value="Fat Loss">Fat Loss</option>
          <option value="Muscle Gain">Muscle Gain</option>
          <option value="Maintenance">Maintenance</option>
        </select>
        <input
          type="number"
          value={weight}
          onChange={(e) => setWeight(e.target.value)}
          placeholder="Weight (kg)"
          className="rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-sm"
          required
        />
        <input
          type="number"
          value={height}
          onChange={(e) => setHeight(e.target.value)}
          placeholder="Height (cm)"
          className="rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-sm"
          required
        />
        <input
          type="number"
          value={age}
          onChange={(e) => setAge(e.target.value)}
          placeholder="Age"
          className="rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-sm"
          required
        />
        <select
          value={diet}
          onChange={(e) => setDiet(e.target.value)}
          className="rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-sm"
        >
          <option value="Vegetarian">Vegetarian</option>
          <option value="Non-Vegetarian">Non-Vegetarian</option>
          <option value="Eggetarian">Eggetarian</option>
          <option value="Vegan">Vegan</option>
        </select>
        <button
          type="submit"
          disabled={saving}
          className="flex items-center justify-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-emerald-400 disabled:opacity-50"
        >
          <CheckCircle2 className="h-4 w-4" />
          {saving ? "Saving..." : "Save Plan"}
        </button>
      </form>
    </div>
  );
}
