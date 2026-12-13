using UnityEngine;
using UnityEngine.UI;
using System.IO;
using System;
using TMPro;

namespace CascadeZero.Gameplay.Narrative
{
    /// <summary>
    /// Plays memory fragments after chamber completion.
    /// Handles holographic visualization and Orio's dialogue.
    /// </summary>
    public class MemoryFragmentPlayer : MonoBehaviour
    {
        [Header("UI")]
        [SerializeField] private GameObject fragmentPanel;
        [SerializeField] private TextMeshProUGUI dialogueText;
        [SerializeField] private TextMeshProUGUI titleText;
        [SerializeField] private Image hologramImage;
        [SerializeField] private Slider progressSlider;

        [Header("Audio")]
        [SerializeField] private AudioSource narrationAudio;
        [SerializeField] private AudioSource ambientAudio;

        [Header("Settings")]
        [SerializeField] private float textSpeed = 50f; // characters per second
        [SerializeField] private float fadeDuration = 1f;

        private bool isPlaying;
        private float textTimer;
        private string currentText;
        private int charIndex;

        public bool IsPlaying => isPlaying;

        public void PlayFragment(string fragmentPath)
        {
            if (isPlaying) return;

            isPlaying = true;
            textTimer = 0f;
            charIndex = 0;

            // Load fragment data
            var fragment = LoadFragment(fragmentPath);
            if (fragment == null)
            {
                Debug.LogError($"Failed to load fragment: {fragmentPath}");
                isPlaying = false;
                return;
            }

            // Show UI
            fragmentPanel.SetActive(true);
            titleText.text = fragment.title;
            currentText = fragment.transcript;
            dialogueText.text = "";

            // Play audio
            if (narrationAudio != null)
            {
                narrationAudio.Play();
            }

            // Start text typing
            progressSlider.maxValue = currentText.Length;
            progressSlider.value = 0;

            Debug.Log($"Playing fragment: {fragment.title}");
        }

        private void Update()
        {
            if (!isPlaying) return;

            textTimer += Time.deltaTime;

            // Type text
            int charsToShow = Mathf.FloorToInt(textTimer * textSpeed);
            if (charsToShow < currentText.Length)
            {
                dialogueText.text = currentText.Substring(0, charsToShow);
                progressSlider.value = charsToShow;
            }
            else
            {
                dialogueText.text = currentText;
                progressSlider.value = currentText.Length;

                // Fragment complete
                StartCoroutine(FadeOut());
            }
        }

        private System.Collections.IEnumerator FadeOut()
        {
            float fadeTimer = 0f;
            while (fadeTimer < fadeDuration)
            {
                fadeTimer += Time.deltaTime;
                float alpha = 1f - (fadeTimer / fadeDuration);
                fragmentPanel.GetComponent<CanvasGroup>().alpha = alpha;
                yield return null;
            }

            fragmentPanel.SetActive(false);
            isPlaying = false;
            Debug.Log("Fragment playback complete.");
        }

        private MemoryFragment LoadFragment(string path)
        {
            // In a real implementation, this would parse the JSON file
            // For now, return a placeholder
            return new MemoryFragment
            {
                title = "The First Light",
                transcript = "Log entry 001. The Core... it's flickering. I can feel the Null creeping closer. But you're here, Ember. You're alive. The Spire remembers you. Let's begin the cascade together.",
                duration = 15f
            };
        }
    }

    [System.Serializable]
    public class MemoryFragment
    {
        public string fragmentId;
        public string title;
        public string transcript;
        public float duration;
        public string narrator;
        public string visualDescription;
    }
}