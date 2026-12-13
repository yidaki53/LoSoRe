using UnityEngine;
using UnityEngine.UI;
using TMPro;
using System.Collections.Generic;
using CascadeZero.Gameplay.Grid;

namespace CascadeZero.Core
{
    /// <summary>
    /// Manages tutorial steps for the Antechamber.
    /// Displays text prompts based on player position and tutorial steps in chamber data.
    /// </summary>
    public class TutorialManager : MonoBehaviour
    {
        [Header("References")]
        [SerializeField] private TMP_Text tutorialText;
        [SerializeField] private CanvasGroup tutorialCanvasGroup;
        [SerializeField] private float fadeDuration = 0.5f;
        [SerializeField] private float displayDuration = 4f;
        
        [Header("Internal")]
        private List<TutorialStep> tutorialSteps;
        private int currentStepIndex = 0;
        private bool isPlaying = false;
        private float stepTimer = 0f;
        
        private void Awake()
        {
            if (tutorialCanvasGroup != null)
            {
                tutorialCanvasGroup.alpha = 0f;
                tutorialCanvasGroup.interactable = false;
                tutorialCanvasGroup.blocksRaycasts = false;
            }
        }
        
        public void Initialize(List<TutorialStep> steps)
        {
            tutorialSteps = steps;
            currentStepIndex = 0;
            isPlaying = true;
            stepTimer = 0f;
            
            if (tutorialSteps != null && tutorialSteps.Count > 0)
            {
                ShowStep(tutorialSteps[0]);
            }
        }
        
        private void Update()
        {
            if (!isPlaying || tutorialSteps == null || tutorialSteps.Count == 0) return;
            
            stepTimer += Time.unscaledDeltaTime;
            
            if (stepTimer >= displayDuration && currentStepIndex < tutorialSteps.Count - 1)
            {
                currentStepIndex++;
                ShowStep(tutorialSteps[currentStepIndex]);
                stepTimer = 0f;
            }
        }
        
        private void ShowStep(TutorialStep step)
        {
            if (tutorialText != null)
            {
                tutorialText.text = step.message;
            }
            
            if (tutorialCanvasGroup != null)
            {
                tutorialCanvasGroup.interactable = true;
                tutorialCanvasGroup.blocksRaycasts = true;
                FadeIn();
            }
            
            Debug.Log($"Tutorial step {currentStepIndex + 1}: {step.message}");
        }
        
        private void FadeIn()
        {
            StopAllCoroutines();
            StartCoroutine(FadeCanvasGroup(tutorialCanvasGroup, 0f, 1f, fadeDuration));
        }
        
        private void FadeOut()
        {
            StopAllCoroutines();
            StartCoroutine(FadeCanvasGroup(tutorialCanvasGroup, 1f, 0f, fadeDuration, () => {
                tutorialCanvasGroup.interactable = false;
                tutorialCanvasGroup.blocksRaycasts = false;
            }));
        }
        
        private System.Collections.IEnumerator FadeCanvasGroup(CanvasGroup canvasGroup, float start, float end, float duration, System.Action onComplete = null)
        {
            float elapsed = 0f;
            while (elapsed < duration)
            {
                elapsed += Time.unscaledDeltaTime;
                float t = elapsed / duration;
                canvasGroup.alpha = Mathf.Lerp(start, end, t);
                yield return null;
            }
            canvasGroup.alpha = end;
            onComplete?.Invoke();
        }
        
        public void CompleteTutorial()
        {
            isPlaying = false;
            FadeOut();
        }
    }
    
    [System.Serializable]
    public class TutorialStep
    {
        public int step;
        public string message;
        public Vector2Int position;
    }
}