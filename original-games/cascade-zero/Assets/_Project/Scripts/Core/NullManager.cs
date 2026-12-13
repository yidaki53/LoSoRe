using UnityEngine;

namespace CascadeZero.Core
{
    /// <summary>
    /// Null Ambience system for Cascade Zero.
    /// Manages the Creeping Null visual/audio effects that intensify between chambers.
    /// The Null is entropy given form, attracted to broken Resonance.
    /// </summary>
    public class NullManager : MonoBehaviour
    {
        public static NullManager Instance { get; private set; }

        [Header("Null Level")]
        [SerializeField, Range(0f, 1f)] private float nullLevel = 0f;
        [SerializeField] private float nullIncreasePerChamber = 0.05f;

        [Header("Visual Effects")]
        [SerializeField] private Renderer nullOverlay;
        [SerializeField] private Material nullMaterial;
        [SerializeField] private ParticleSystem nullParticles;
        [SerializeField] private Camera mainCamera;

        [Header("Audio")]
        [SerializeField] private AudioSource nullAmbience;
        [SerializeField] private float minPitch = 0.8f;
        [SerializeField] private float maxPitch = 1.2f;

        [Header("Screen Effects")]
        [SerializeField] private float screenShakeIntensity = 0f;
        [SerializeField] private float colorDesaturation = 0f;

        public float NullLevel => nullLevel;

        private void Awake()
        {
            if (Instance == null) { Instance = this; DontDestroyOnLoad(gameObject); }
            else { Destroy(gameObject); return; }
        }

        private void Update()
        {
            UpdateNullEffects();
        }

        private void UpdateNullEffects()
        {
            // Update overlay transparency based on null level
            if (nullMaterial != null)
            {
                var color = nullMaterial.GetColor("_Color");
                color.a = nullLevel * 0.5f;
                nullMaterial.SetColor("_Color", color);
            }

            // Update particle emission rate
            if (nullParticles != null)
            {
                var emission = nullParticles.emission;
                emission.rateOverTime = nullLevel * 50f;
                // nullParticles.emission is read-only, apply via module directly
            }

            // Update audio pitch and volume
            if (nullAmbience != null)
            {
                nullAmbience.pitch = Mathf.Lerp(minPitch, maxPitch, nullLevel);
                nullAmbience.volume = nullLevel * 0.5f;
            }

            // Screen shake intensity
            if (mainCamera != null && nullLevel > 0.5f)
            {
                float shake = (nullLevel - 0.5f) * screenShakeIntensity;
                mainCamera.transform.position = new Vector3(
                    Random.Range(-shake, shake),
                    Random.Range(-shake, shake),
                    mainCamera.transform.position.z
                );
            }
        }

        public void IncreaseNull(float amount)
        {
            nullLevel = Mathf.Clamp01(nullLevel + amount);
            Debug.Log($"Null level increased to {nullLevel:F2}");
        }

        public void DecreaseNull(float amount)
        {
            nullLevel = Mathf.Clamp01(nullLevel - amount);
            Debug.Log($"Null level decreased to {nullLevel:F2}");
        }

        public void SetNullLevel(float level)
        {
            nullLevel = Mathf.Clamp01(level);
        }

        public void OnChamberComplete()
        {
            // Completing a chamber reduces the Null slightly
            DecreaseNull(0.02f);
        }

        public void OnChamberFailed()
        {
            // Failing a chamber increases the Null
            IncreaseNull(nullIncreasePerChamber);
        }
    }
}