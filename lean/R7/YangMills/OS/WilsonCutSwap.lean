import YangMills.OS.WilsonTorusOS

/-! # Fubini across a single shared time layer -/

noncomputable section
namespace YangMills.OS.SpatialGraph
open MeasureTheory Slice
open scoped RealInnerProductSpace

theorem continuous_average {X Y : Type} [TopologicalSpace X] [TopologicalSpace Y]
    [CompactSpace Y] [MeasurableSpace Y] [BorelSpace Y]
    (ν : Measure Y) [IsProbabilityMeasure ν] {f : X → Y → ℝ}
    (hf : Continuous (fun z : X × Y => f z.1 z.2)) :
    Continuous (fun x => ∫ y, f x y ∂ν) := by
  let F : C(X × Y, ℝ) := ⟨_,hf⟩
  have h : Continuous (fun x => ⟪inc ν 1, inc ν (F.curry x)⟫) := (continuous_const (y := inc ν 1) (X := X)).inner
    ((inc ν).continuous.comp F.curry.continuous)
  simp only [inner_inc, ContinuousMap.one_apply, one_mul] at h
  exact h

section
variable {X Y : Type}
  [TopologicalSpace X] [CompactSpace X] [SecondCountableTopology X]
  [MeasurableSpace X] [BorelSpace X]
  [TopologicalSpace Y] [CompactSpace Y] [SecondCountableTopology Y]
  [MeasurableSpace Y] [BorelSpace Y]
  (μ : Measure X) [IsProbabilityMeasure μ] (ν : Measure Y) [IsProbabilityMeasure ν]

theorem swap_average (f : X → Y → ℝ) (hf : Continuous (fun p : X × Y => f p.1 p.2)) :
    (∫ x, ∫ y, f x y ∂ν ∂μ) = ∫ y, ∫ x, f x y ∂μ ∂ν :=
  integral_integral_swap (test_integrable hf)

theorem split_average (f : X → Y → ℝ) (hf : Continuous (fun p : X × Y => f p.1 p.2)) :
    (∫ z, f z.1 z.2 ∂μ.prod ν) = ∫ x, ∫ y, f x y ∂ν ∂μ :=
  integral_prod _ (test_integrable hf)

end

section
variable {X A U V : Type}
  [TopologicalSpace X] [CompactSpace X] [SecondCountableTopology X]
  [MeasurableSpace X] [BorelSpace X]
  [TopologicalSpace A] [CompactSpace A] [SecondCountableTopology A]
  [MeasurableSpace A] [BorelSpace A] [Group A] [MeasurableInv A] [ContinuousInv A]
  [TopologicalSpace U] [CompactSpace U] [SecondCountableTopology U]
  [MeasurableSpace U] [BorelSpace U]
  [TopologicalSpace V] [CompactSpace V] [SecondCountableTopology V]
  [MeasurableSpace V] [BorelSpace V]
  (μ : Measure X) [IsProbabilityMeasure μ] (ν : Measure A) [IsProbabilityMeasure ν]
  [ν.IsInvInvariant] (ρ : Measure U) [IsProbabilityMeasure ρ]
  (σ : Measure V) [IsProbabilityMeasure σ]

theorem flip_layer (F : X → A → X → ℝ)
    (hF : Continuous (fun p : X × A × X => F p.1 p.2.1 p.2.2)) :
    (∫ x, ∫ z, F x z.1 z.2 ∂ν.prod μ ∂μ) =
      ∫ y, ∫ z, F z.2 z.1⁻¹ y ∂ν.prod μ ∂μ := by
  have hc {B : Type} [TopologicalSpace B] {x : B → X} {a : B → A} {y : B → X}
      (hx : Continuous x) (ha : Continuous a) (hy : Continuous y) :
      Continuous (fun b => F (x b) (a b) (y b)) := hF.comp (hx.prodMk (ha.prodMk hy))
  have split₁ (x : X) := split_average ν μ (F x) (hc continuous_const continuous_fst continuous_snd)
  have split₂ (y : X) := split_average ν μ (fun a x => F x a⁻¹ y)
    (hc continuous_snd continuous_fst.inv continuous_const)
  simp_rw [split₁,split₂]
  rw [swap_average μ ν (fun x a => ∫ y, F x a y ∂μ)
        (continuous_average μ (f := fun z : X × A => F z.1 z.2) (hc continuous_fst.fst continuous_fst.snd continuous_snd)),
      swap_average μ ν (fun y a => ∫ x, F x a⁻¹ y ∂μ)
        (continuous_average μ (f := fun z : X × A => fun x => F x z.2⁻¹ z.1)
          (hc continuous_snd continuous_fst.snd.inv continuous_fst.fst)),
      integral_inv_eq_self (fun a => ∫ y, ∫ x, F x a y ∂μ ∂μ) ν]
  apply integral_congr_ae
  filter_upwards [] with a
  exact swap_average μ μ _ (hc continuous_fst continuous_const continuous_snd)

omit [SecondCountableTopology V] in
theorem cut_swap (f : X → U → A × X → V → ℝ)
    (hf : Continuous (fun p : ((X × (A × X)) × U) × V => f p.1.1.1 p.1.2 p.1.1.2 p.2)) :
    (∫ x, ∫ u, ∫ z, ∫ v, f x u z v ∂σ ∂ν.prod μ ∂ρ ∂μ) =
      ∫ y, ∫ z, ∫ u, ∫ v, f z.2 u (z.1⁻¹,y) v ∂σ ∂ρ ∂ν.prod μ ∂μ := by
  have hc := continuous_average σ (f := fun p : (X × (A × X)) × U =>
    f p.1.1 p.2 p.1.2) hf
  refine Eq.trans ?_ (flip_layer μ ν (fun x a y => ∫ u, ∫ v, f x u (a,y) v ∂σ ∂ρ)
    (continuous_average ρ (f := fun p : X × A × X => fun u => ∫ v, f p.1 u p.2 v ∂σ) hc))
  apply integral_congr_ae
  filter_upwards [] with x
  exact swap_average ρ (ν.prod μ) (fun u z => ∫ v, f x u z v ∂σ)
    (hc.comp ((continuous_const.prodMk continuous_snd).prodMk continuous_fst))

end
end YangMills.OS.SpatialGraph
