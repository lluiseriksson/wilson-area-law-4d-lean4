import YangMills.OS.WilsonAreaLaw

/- Review corollary. All clauses use the DLR witness returned by R10. -/
open MeasureTheory Filter Topology YangMills.OS YangMills.OS.SpatialGraph
open Thermo TwoSided
open scoped WilsonCylinder
set_option synthInstance.maxSize 4096

theorem WilsonReview.commonLaw {k : ℕ} [NeZero k] {β : ℝ} (hk : 2 ≤ k)
    (hb : 0 < β) (hw : β ≤ Real.log (393/392) / 4) :
    5 ≤ stringTensionBound β ∧
    ∃ (μ : ProbabilityMeasure (Config k)) (L : Limit hb id μ),
      DLR β μ ∧ (∀ ν, DLR β ν ↔ ν = μ) ∧ Hypercubic μ ∧
      (∀ R : ℕ → Finset Point, Exhausts R → ∀ w : ℕ → Config k,
        Tendsto (fun n => gibbs (R n) β (w n)) atTop (𝓝 μ)) ∧
      (∀ (P Q : Finset Point) (F G : C(Config k,ℂ)), OnSitesℂ P F → OnSitesℂ Q G →
        ∀ z, ‖covarianceℂ μ F G z‖ ≤ prefactor β P Q F G *
          Real.exp (-(length₁ z : ℝ) / lengthBound β)) ∧
      (∀ (x : Point) (i j : Axis), i ≠ j → ∀ a b : ℕ,
        ‖meanℂ μ (wilsonWord k (rectangleWord x i j a b))‖ ≤ areaFactor β ^ (a * b)) ∧
      (∀ (x : Point) (i j : Axis), i ≠ j →
        0 < (meanℂ μ (wilsonWord k (rectangleWord x i j 1 1))).re) ∧
      ∃ (H : Type) (_ : NormedAddCommGroup H) (_ : InnerProductSpace ℝ H)
        (_ : CompleteSpace H) (A : Reconstruction μ H), EuclideanOS A L := by
  obtain ⟨_,hs,μ,L,h,hu,hc,_,hp,ho⟩ := sun_3d_area_law hk hb hw
  exact ⟨hs,μ,L,h,hu,hc,fun _ e => h.exhaustion hb hw e,
    fun _ _ _ _ hf hg => h.rate_complex hb hw hf hg,
    fun x _ _ hij => h.rectangle_power hk hb hw x hij,hp,ho⟩

#check WilsonReview.commonLaw
#print axioms WilsonReview.commonLaw
