using UnityEngine;
using UnityEngine.UI;
using TMPro;
using System.Collections;

namespace CascadeZero.Core
{
    /// <summary>
    /// Handles Orio's dialogue display for narrative delivery.
    /// Shows dialogue boxes with typewriter effect.
    /// </summary>
    public class OrioDialogue : MonoBehaviour
    {
        [Header("UI References")]
        [SerializeField] private CanvasGroup dialogueCanvasGroup;
        [SerializeField] private TMP_Text dialogueText;
        [SerializeField] private Image dialoguePortrait;
        [SerializeField] private Sprite orioPortrait;
        
        [Header("Settings")]
        [SerializeField] private float typewriterSpeed = 0.05f;
        [SerializeField] private float displayDuration = 4f;
        [SerializeField] private float fadeDuration = 0.5f;
        
        private Coroutine currentCoroutine;
        private bool isShowing = false;
        
        private void Awake()
        {
            if (dialogueCanvasGroup != null)
            {
                dialogueCanvasGroup.alpha = 0f;
                dialogueCanvasGroup.interactable = false;
                dialogueCanvasGroup.blocksRaycasts = false;
            }
            
            if (dialoguePortrait != null && orioPortrait != null)
            {
                dialoguePortrait.sprite = orioPortrait;
            }
        }
        
        public void ShowDialogue(string text)
        {
            if (isShowing && currentCoroutine != null)
            {
                StopCoroutine(currentCoroutine);
            }
            
            currentCoroutine = StartCoroutine(ShowDialogueCoroutine(text));
        }
        
        private IEnumerator ShowDialogueCoroutine(string text)
        {
            isShowing = true;
            
            if (dialogueCanvasGroup != null)
            {
                dialogueCanvasGroup.interactable = true;
                dialogueCanvasGroup.blocksRaycasts = true;
                yield return FadeCanvasGroup(dialogueCanvasGroup, 0f, 1f, fadeDuration);
            }
            
            if (dialogueText != null)
            {
                dialogueText.text = "";
                foreach (char c in text)
                {
                    dialogueText.text += c;
                    yield return new WaitForSeconds(typewriterSpeed);
                }
            }
            
            yield return new WaitForSeconds(displayDuration);
            
            if (dialogueCanvasGroup != null)
            {
                yield return FadeCanvasGroup(dialogueCanvasGroup, 1f, 0f, fadeDuration);
                dialogueCanvasGroup.interactable = false;
                dialogueCanvasGroup.blocksRaycasts = false;
            }
            
            isShowing = false;
        }
        
        private IEnumerator FadeCanvasGroup(CanvasGroup canvasGroup, float start, float end, float duration)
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
        }
    }
}