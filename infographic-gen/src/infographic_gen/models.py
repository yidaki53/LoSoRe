"""Pydantic models for fact data and rendering context."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class OutputFormat(str, Enum):
    """Supported output formats."""
    PNG = "png"
    SVG = "svg"
    PDF = "pdf"
    MP4 = "mp4"
    GIF = "gif"
    HTML = "html"


class SectionType(str, Enum):
    """Types of infographic sections."""
    SUMMARY = "summary"
    TITLE = "title"
    TEXT = "text"
    BAR_CHART = "bar_chart"
    LINE_CHART = "line_chart"
    PIE_CHART = "pie_chart"
    TIMELINE = "timeline"
    FLOWCHART = "flowchart"
    COMPARISON = "comparison"
    METRIC = "metric"
    IMAGE = "image"


class MetricData(BaseModel):
    """Data for a metric card."""
    label: str = Field(..., description="Metric label")
    value: str = Field(..., description="Metric value")
    delta: Optional[str] = Field(None, description="Change from previous")
    trend: Optional[str] = Field(None, description="Trend: up, down, neutral")
    color: Optional[str] = Field(None, description="Accent color")


class BarChartData(BaseModel):
    """Data for a bar chart."""
    labels: List[str] = Field(..., description="Category labels")
    values: List[float] = Field(..., description="Values for each category")
    colors: Optional[List[str]] = Field(None, description="Colors for each bar")
    title: Optional[str] = Field(None, description="Chart title")
    x_label: Optional[str] = Field(None, description="X-axis label")
    y_label: Optional[str] = Field(None, description="Y-axis label")


class TimelineData(BaseModel):
    """Data for a timeline."""
    milestones: List[Dict[str, Any]] = Field(..., description="Timeline milestones")
    title: Optional[str] = Field(None, description="Timeline title")
    start_date: Optional[str] = Field(None, description="Start date")
    end_date: Optional[str] = Field(None, description="End date")


class ComparisonData(BaseModel):
    """Data for a comparison table."""
    headers: List[str] = Field(..., description="Column headers")
    rows: List[List[str]] = Field(..., description="Data rows")
    title: Optional[str] = Field(None, description="Table title")


class FactSection(BaseModel):
    """A section of the infographic."""
    type: SectionType = Field(..., description="Section type")
    title: Optional[str] = Field(None, description="Section title")
    content: Optional[str] = Field(None, description="Text content")
    data: Optional[Dict[str, Any]] = Field(None, description="Structured data")
    style: Optional[Dict[str, Any]] = Field(None, description="Custom styling")

    @field_validator('data')
    @classmethod
    def validate_data_for_type(cls, v, info):
        """Validate data matches section type."""
        if v is None:
            return v
        
        section_type = info.data.get('type')
        if section_type == SectionType.BAR_CHART:
            # Validate bar chart data
            if 'labels' not in v or 'values' not in v:
                raise ValueError("Bar chart data requires 'labels' and 'values'")
        elif section_type == SectionType.TIMELINE:
            # Validate timeline data
            if 'milestones' not in v:
                raise ValueError("Timeline data requires 'milestones'")
        elif section_type == SectionType.COMPARISON:
            # Validate comparison data
            if 'headers' not in v or 'rows' not in v:
                raise ValueError("Comparison data requires 'headers' and 'rows'")
        
        return v


class FactBundle(BaseModel):
    """Complete fact bundle for infographic generation."""
    title: Optional[str] = Field(None, description="Main title")
    subtitle: Optional[str] = Field(None, description="Subtitle")
    sections: List[FactSection] = Field(
        default_factory=list, description="Infographic sections"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Additional metadata"
    )
    created_at: datetime = Field(default_factory=datetime.now)


class RenderContext(BaseModel):
    """Rendering context with theme and dimensions."""
    theme: Any = Field(..., description="Theme object")
    output_format: OutputFormat = Field(..., description="Output format")
    width: int = Field(1200, gt=0, description="Width in pixels")
    height: int = Field(800, gt=0, description="Height in pixels")
    dpi: int = Field(300, gt=0, description="Dots per inch")
    padding: int = Field(40, ge=0, description="Padding in pixels")
    baseline_grid: int = Field(8, gt=0, description="Baseline grid size in pixels")


class LayoutConfig(BaseModel):
    """Layout configuration."""
    grid_columns: int = Field(12, ge=1, le=24, description="Grid columns")
    gutter_width: int = Field(20, ge=0, description="Gutter width in pixels")
    row_height: int = Field(60, ge=0, description="Row height in pixels")
    max_width: int = Field(1400, gt=0, description="Maximum width in pixels")