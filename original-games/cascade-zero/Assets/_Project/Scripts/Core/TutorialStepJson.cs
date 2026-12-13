using System;
using UnityEngine;

namespace CascadeZero.Core
{
    [System.Serializable]
    public class TutorialStepJson
    {
        public int stepId;
        public string description;
        public string triggerCondition;
        public float delay;
        public Vector2Int position;
    }

    [System.Serializable]
    public class Vec2Json
    {
        public int x;
        public int y;
    }
}
