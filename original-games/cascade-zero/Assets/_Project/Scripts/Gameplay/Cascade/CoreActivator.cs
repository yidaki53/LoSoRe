using UnityEngine;
using CascadeZero.Gameplay.Grid;

namespace CascadeZero.Gameplay.Cascade
{
    /// <summary>
    /// Core activator that triggers when cascade reaches the Core.
    /// Handles particle effects, screen flash, and sound.
    /// </summary>
    public class CoreActivator : MonoBehaviour
    {
        [Header("Visual")]
        [SerializeField] private ParticleSystem activationParticles;
        [SerializeField] private Light coreLight;
        [SerializeField] private Renderer coreRenderer;
        [SerializeField] private Color inactiveColor = Color.gray;
        [SerializeField] private Color activeColor = Color.cyan;

        [Header("Audio")]
        [SerializeField] private AudioSource activationSound;
        [SerializeField] private AudioClip activationClip;

        [Header("Screen Effects")]
        [SerializeField] private float flashDuration = 0.5f;
        [SerializeField] private float pulseDuration = 2f;

        private Vector2Int corePosition;
        private bool isActive;
        private float pulseTimer;

        public bool IsActive => isActive;

        public void SetPosition(Vector2Int position)
        {
            corePosition = position;
            transform.position = new Vector3(position.x * 32f, position.y * 32f, 0);
            isActive = false;
            UpdateVisuals();
        }

        public void Activate()
        {
            if (isActive) return;

            isActive = true;
            pulseTimer = 0f;

            // Play particles
            if (activationParticles != null)
            {
                activationParticles.Play();
            }

            // Play sound
            if (activationSound != null && activationClip != null)
            {
                activationSound.clip = activationClip;
                activationSound.Play();
            }

            // Update visuals
            UpdateVisuals();

            Debug.Log("Core activated! Cascade complete.");
        }

        private void Update()
        {
            if (!isActive) return;

            pulseTimer += Time.deltaTime;

            // Pulse effect
            if (coreLight != null)
            {
                float pulse = Mathf.PingPong(pulseTimer / pulseDuration, 1f);
                coreLight.intensity = 1f + pulse * 2f;
                coreLight.range = 5f + pulse * 3f;
            }

            // Core renderer pulse
            if (coreRenderer != null)
            {
                float scale = 1f + Mathf.PingPong(pulseTimer / pulseDuration, 0.2f);
                transform.localScale = Vector3.one * scale;
            }
        }

        private void UpdateVisuals()
        {
            if (coreRenderer != null)
            {
                coreRenderer.material.color = isActive ? activeColor : inactiveColor;
            }

            if (coreLight != null)
            {
                coreLight.color = isActive ? activeColor : inactiveColor;
                coreLight.enabled = isActive;
            }
        }
    }
}