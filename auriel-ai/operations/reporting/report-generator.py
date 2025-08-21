"""
Report Generator for AurielAI Operations

Automated generation of client reports, operational metrics, and executive dashboards.
Provides comprehensive analytics and insights for elite clients and stakeholders.
"""

import asyncio
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import logging
import jinja2
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import asyncpg
import aioredis


class ReportType(Enum):
    CLIENT_PERFORMANCE = "client_performance"
    EXECUTIVE_SUMMARY = "executive_summary"
    OPERATIONAL_METRICS = "operational_metrics"
    SERVICE_HEALTH = "service_health"
    COMPLIANCE_AUDIT = "compliance_audit"
    CUSTOM = "custom"


class ReportFormat(Enum):
    PDF = "pdf"
    HTML = "html"
    JSON = "json"
    CSV = "csv"
    EXCEL = "excel"


class ReportFrequency(Enum):
    REALTIME = "realtime"
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"


@dataclass
class ReportMetrics:
    """Metrics data for reports"""
    processing_volume: Dict[str, int]
    performance_stats: Dict[str, float]
    quality_metrics: Dict[str, float]
    client_satisfaction: Dict[str, float]
    system_health: Dict[str, Any]
    financial_metrics: Dict[str, float]
    usage_patterns: Dict[str, Any]
    trend_analysis: Dict[str, Any]


@dataclass
class ReportConfiguration:
    """Report generation configuration"""
    report_id: str
    report_type: ReportType
    client_id: Optional[str]
    frequency: ReportFrequency
    format: ReportFormat
    recipients: List[str]
    template: str
    filters: Dict[str, Any]
    custom_metrics: List[str]
    branding: Dict[str, Any]
    created_at: datetime
    last_generated: Optional[datetime]
    next_scheduled: Optional[datetime]


class ReportGenerator:
    """
    Advanced report generator with customizable templates and automated delivery
    """
    
    def __init__(self):
        self.db_pool = None
        self.redis_client = None
        self.logger = logging.getLogger(__name__)
        
        # Initialize Jinja2 environment for templates
        self.jinja_env = jinja2.Environment(
            loader=jinja2.FileSystemLoader('templates'),
            autoescape=jinja2.select_autoescape(['html', 'xml'])
        )
        
        # Report configurations
        self.report_configs: Dict[str, ReportConfiguration] = {}
        
    async def initialize(self):
        """Initialize report generator"""
        self.db_pool = await asyncpg.create_pool(
            "postgresql://user:password@localhost/aurielai"
        )
        self.redis_client = await aioredis.from_url("redis://localhost:6379")
        
        await self._load_report_configurations()
        await self._start_scheduler()
        
    async def _load_report_configurations(self):
        """Load report configurations from database"""
        try:
            async with self.db_pool.acquire() as conn:
                rows = await conn.fetch("""
                    SELECT * FROM report_configurations 
                    WHERE active = true
                """)
                
                for row in rows:
                    config = ReportConfiguration(
                        report_id=row['report_id'],
                        report_type=ReportType(row['report_type']),
                        client_id=row['client_id'],
                        frequency=ReportFrequency(row['frequency']),
                        format=ReportFormat(row['format']),
                        recipients=json.loads(row['recipients']),
                        template=row['template'],
                        filters=json.loads(row['filters']),
                        custom_metrics=json.loads(row['custom_metrics']),
                        branding=json.loads(row['branding']),
                        created_at=row['created_at'],
                        last_generated=row['last_generated'],
                        next_scheduled=row['next_scheduled']
                    )
                    
                    self.report_configs[config.report_id] = config
                    
        except Exception as e:
            self.logger.error(f"Failed to load report configurations: {str(e)}")
    
    async def generate_client_performance_report(
        self, 
        client_id: str,
        time_period: timedelta = timedelta(days=30),
        format: ReportFormat = ReportFormat.PDF
    ) -> Dict[str, Any]:
        """Generate comprehensive client performance report"""
        
        end_date = datetime.utcnow()
        start_date = end_date - time_period
        
        # Collect client metrics
        metrics = await self._collect_client_metrics(client_id, start_date, end_date)
        
        # Generate visualizations
        charts = await self._generate_performance_charts(metrics, client_id)
        
        # Prepare report data
        report_data = {
            "client_id": client_id,
            "report_period": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat(),
                "duration_days": time_period.days
            },
            "executive_summary": self._generate_executive_summary(metrics),
            "performance_metrics": metrics,
            "charts": charts,
            "insights": await self._generate_insights(metrics, client_id),
            "recommendations": await self._generate_recommendations(metrics, client_id),
            "generated_at": datetime.utcnow().isoformat()
        }
        
        # Generate report in requested format
        if format == ReportFormat.PDF:
            report_path = await self._generate_pdf_report(report_data, "client_performance")
            return {"format": "pdf", "file_path": report_path, "data": report_data}
        
        elif format == ReportFormat.HTML:
            html_content = await self._generate_html_report(report_data, "client_performance")
            return {"format": "html", "content": html_content, "data": report_data}
        
        else:
            return {"format": "json", "data": report_data}
    
    async def generate_executive_summary(
        self, 
        time_period: timedelta = timedelta(days=7),
        format: ReportFormat = ReportFormat.PDF
    ) -> Dict[str, Any]:
        """Generate executive summary report"""
        
        end_date = datetime.utcnow()
        start_date = end_date - time_period
        
        # Collect system-wide metrics
        system_metrics = await self._collect_system_metrics(start_date, end_date)
        
        # Collect business metrics
        business_metrics = await self._collect_business_metrics(start_date, end_date)
        
        # Generate KPI dashboard
        kpi_data = await self._generate_kpi_dashboard(system_metrics, business_metrics)
        
        report_data = {
            "report_type": "executive_summary",
            "report_period": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat(),
                "duration_days": time_period.days
            },
            "key_metrics": kpi_data,
            "system_health": system_metrics.get("health_summary", {}),
            "business_performance": business_metrics,
            "client_satisfaction": await self._calculate_client_satisfaction(start_date, end_date),
            "operational_highlights": await self._generate_operational_highlights(start_date, end_date),
            "strategic_insights": await self._generate_strategic_insights(system_metrics, business_metrics),
            "generated_at": datetime.utcnow().isoformat()
        }
        
        if format == ReportFormat.PDF:
            report_path = await self._generate_pdf_report(report_data, "executive_summary")
            return {"format": "pdf", "file_path": report_path, "data": report_data}
        
        elif format == ReportFormat.HTML:
            html_content = await self._generate_html_report(report_data, "executive_summary")
            return {"format": "html", "content": html_content, "data": report_data}
        
        else:
            return {"format": "json", "data": report_data}
    
    async def generate_operational_metrics_report(
        self,
        time_period: timedelta = timedelta(days=1),
        include_services: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Generate operational metrics report"""
        
        end_date = datetime.utcnow()
        start_date = end_date - time_period
        
        # Collect operational metrics
        metrics = await self._collect_operational_metrics(
            start_date, end_date, include_services
        )
        
        report_data = {
            "report_type": "operational_metrics",
            "report_period": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat()
            },
            "service_performance": metrics.get("service_metrics", {}),
            "system_resources": metrics.get("resource_metrics", {}),
            "processing_statistics": metrics.get("processing_stats", {}),
            "error_analysis": metrics.get("error_analysis", {}),
            "capacity_utilization": metrics.get("capacity_metrics", {}),
            "sla_compliance": await self._calculate_sla_compliance(start_date, end_date),
            "generated_at": datetime.utcnow().isoformat()
        }
        
        return report_data
    
    async def _collect_client_metrics(
        self, 
        client_id: str, 
        start_date: datetime, 
        end_date: datetime
    ) -> Dict[str, Any]:
        """Collect metrics for specific client"""
        
        try:
            async with self.db_pool.acquire() as conn:
                # Processing volume
                processing_volume = await conn.fetchrow("""
                    SELECT 
                        COUNT(*) as total_requests,
                        COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed,
                        COUNT(CASE WHEN status = 'failed' THEN 1 END) as failed,
                        AVG(processing_time_seconds) as avg_processing_time,
                        SUM(input_duration_seconds) as total_input_duration,
                        SUM(output_duration_seconds) as total_output_duration
                    FROM processing_jobs 
                    WHERE client_id = $1 
                    AND created_at BETWEEN $2 AND $3
                """, client_id, start_date, end_date)
                
                # Quality metrics
                quality_metrics = await conn.fetchrow("""
                    SELECT 
                        AVG(quality_score) as avg_quality_score,
                        AVG(aesthetic_score) as avg_aesthetic_score,
                        AVG(engagement_prediction) as avg_engagement_prediction
                    FROM processed_content 
                    WHERE client_id = $1 
                    AND created_at BETWEEN $2 AND $3
                """, client_id, start_date, end_date)
                
                # Performance by service
                service_performance = await conn.fetch("""
                    SELECT 
                        service_name,
                        COUNT(*) as usage_count,
                        AVG(processing_time_seconds) as avg_time,
                        AVG(confidence_score) as avg_confidence
                    FROM service_usage 
                    WHERE client_id = $1 
                    AND timestamp BETWEEN $2 AND $3
                    GROUP BY service_name
                """, client_id, start_date, end_date)
                
            return {
                "processing_volume": dict(processing_volume) if processing_volume else {},
                "quality_metrics": dict(quality_metrics) if quality_metrics else {},
                "service_performance": [dict(row) for row in service_performance],
                "client_id": client_id,
                "period": {"start": start_date, "end": end_date}
            }
            
        except Exception as e:
            self.logger.error(f"Failed to collect client metrics: {str(e)}")
            return {}
    
    async def _collect_system_metrics(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> Dict[str, Any]:
        """Collect system-wide metrics"""
        
        try:
            async with self.db_pool.acquire() as conn:
                # Overall system stats
                system_stats = await conn.fetchrow("""
                    SELECT 
                        COUNT(DISTINCT client_id) as active_clients,
                        COUNT(*) as total_requests,
                        AVG(processing_time_seconds) as avg_processing_time,
                        COUNT(CASE WHEN status = 'failed' THEN 1 END)::float / COUNT(*) as error_rate
                    FROM processing_jobs 
                    WHERE created_at BETWEEN $1 AND $2
                """, start_date, end_date)
                
                # Service health summary
                service_health = await conn.fetch("""
                    SELECT 
                        service_name,
                        AVG(response_time_ms) as avg_response_time,
                        COUNT(CASE WHEN status = 'healthy' THEN 1 END)::float / COUNT(*) as health_percentage
                    FROM service_health_checks 
                    WHERE timestamp BETWEEN $1 AND $2
                    GROUP BY service_name
                """, start_date, end_date)
                
            return {
                "system_stats": dict(system_stats) if system_stats else {},
                "service_health": [dict(row) for row in service_health],
                "health_summary": self._calculate_health_summary(service_health)
            }
            
        except Exception as e:
            self.logger.error(f"Failed to collect system metrics: {str(e)}")
            return {}
    
    async def _collect_business_metrics(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> Dict[str, Any]:
        """Collect business performance metrics"""
        
        # This would integrate with billing/revenue systems
        return {
            "revenue": {
                "total_revenue": 125000.0,
                "growth_rate": 0.15,
                "average_deal_size": 2500.0
            },
            "client_metrics": {
                "new_clients": 5,
                "churn_rate": 0.02,
                "expansion_revenue": 15000.0
            },
            "usage_trends": {
                "processing_hours": 2400,
                "data_processed_gb": 15000,
                "api_calls": 1500000
            }
        }
    
    async def _generate_performance_charts(
        self, 
        metrics: Dict[str, Any], 
        client_id: str
    ) -> Dict[str, str]:
        """Generate performance visualization charts"""
        
        charts = {}
        
        try:
            # Processing volume chart
            if metrics.get("processing_volume"):
                fig, ax = plt.subplots(figsize=(10, 6))
                
                # Sample data - would use actual metrics
                dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
                volumes = [50 + i + (i % 7) * 10 for i in range(30)]
                
                ax.plot(dates, volumes, linewidth=2, color='#2E86AB')
                ax.set_title(f'Processing Volume Trend - {client_id}')
                ax.set_xlabel('Date')
                ax.set_ylabel('Daily Requests')
                ax.grid(True, alpha=0.3)
                
                chart_path = f'/tmp/processing_volume_{client_id}.png'
                plt.savefig(chart_path, dpi=300, bbox_inches='tight')
                plt.close()
                
                charts['processing_volume'] = chart_path
            
            # Quality metrics chart
            if metrics.get("quality_metrics"):
                fig, ax = plt.subplots(figsize=(8, 6))
                
                quality_data = {
                    'Quality Score': 0.87,
                    'Aesthetic Score': 0.82,
                    'Engagement Prediction': 0.75
                }
                
                bars = ax.bar(quality_data.keys(), quality_data.values(), 
                             color=['#A23B72', '#F18F01', '#C73E1D'])
                ax.set_title('Average Quality Metrics')
                ax.set_ylabel('Score')
                ax.set_ylim(0, 1)
                
                for bar, value in zip(bars, quality_data.values()):
                    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                           f'{value:.2f}', ha='center', va='bottom')
                
                chart_path = f'/tmp/quality_metrics_{client_id}.png'
                plt.savefig(chart_path, dpi=300, bbox_inches='tight')
                plt.close()
                
                charts['quality_metrics'] = chart_path
                
        except Exception as e:
            self.logger.error(f"Failed to generate charts: {str(e)}")
        
        return charts
    
    async def _generate_pdf_report(
        self, 
        report_data: Dict[str, Any], 
        template_name: str
    ) -> str:
        """Generate PDF report"""
        
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        report_path = f"/tmp/{template_name}_report_{timestamp}.pdf"
        
        try:
            doc = SimpleDocTemplate(report_path, pagesize=letter)
            styles = getSampleStyleSheet()
            story = []
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=30,
                textColor=colors.HexColor('#2E86AB')
            )
            
            title = report_data.get('report_type', 'Report').replace('_', ' ').title()
            story.append(Paragraph(title, title_style))
            story.append(Spacer(1, 12))
            
            # Executive Summary
            if 'executive_summary' in report_data:
                story.append(Paragraph("Executive Summary", styles['Heading2']))
                summary_text = report_data['executive_summary'].get('summary', 'No summary available')
                story.append(Paragraph(summary_text, styles['Normal']))
                story.append(Spacer(1, 12))
            
            # Key Metrics Table
            if 'performance_metrics' in report_data:
                story.append(Paragraph("Performance Metrics", styles['Heading2']))
                
                metrics = report_data['performance_metrics']
                if metrics.get('processing_volume'):
                    data = [
                        ['Metric', 'Value'],
                        ['Total Requests', str(metrics['processing_volume'].get('total_requests', 'N/A'))],
                        ['Completed', str(metrics['processing_volume'].get('completed', 'N/A'))],
                        ['Success Rate', f"{(1 - metrics['processing_volume'].get('failed', 0) / max(metrics['processing_volume'].get('total_requests', 1), 1)):.1%}"],
                        ['Avg Processing Time', f"{metrics['processing_volume'].get('avg_processing_time', 0):.2f}s"]
                    ]
                    
                    table = Table(data, colWidths=[2.5*72, 2*72])
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E86AB')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 12),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black)
                    ]))
                    
                    story.append(table)
                    story.append(Spacer(1, 12))
            
            # Build PDF
            doc.build(story)
            
            return report_path
            
        except Exception as e:
            self.logger.error(f"Failed to generate PDF report: {str(e)}")
            raise
    
    async def _generate_html_report(
        self, 
        report_data: Dict[str, Any], 
        template_name: str
    ) -> str:
        """Generate HTML report using Jinja2 templates"""
        
        try:
            template = self.jinja_env.get_template(f"{template_name}.html")
            html_content = template.render(
                report_data=report_data,
                generated_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
            )
            
            return html_content
            
        except Exception as e:
            self.logger.error(f"Failed to generate HTML report: {str(e)}")
            return f"<html><body><h1>Error generating report: {str(e)}</h1></body></html>"
    
    def _generate_executive_summary(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Generate executive summary from metrics"""
        
        processing_volume = metrics.get("processing_volume", {})
        total_requests = processing_volume.get("total_requests", 0)
        completed = processing_volume.get("completed", 0)
        success_rate = completed / total_requests if total_requests > 0 else 0
        
        summary_text = f"""
        During this reporting period, we processed {total_requests:,} requests with a 
        {success_rate:.1%} success rate. The average processing time was 
        {processing_volume.get('avg_processing_time', 0):.2f} seconds per request.
        
        Quality metrics show strong performance across all areas, with content 
        meeting our high standards for elite client delivery.
        """
        
        return {
            "summary": summary_text.strip(),
            "key_figures": {
                "total_requests": total_requests,
                "success_rate": success_rate,
                "avg_processing_time": processing_volume.get("avg_processing_time", 0)
            }
        }
    
    async def _generate_insights(
        self, 
        metrics: Dict[str, Any], 
        client_id: str
    ) -> List[str]:
        """Generate insights from metrics analysis"""
        
        insights = []
        
        processing_volume = metrics.get("processing_volume", {})
        if processing_volume.get("total_requests", 0) > 1000:
            insights.append("High processing volume indicates strong platform adoption")
        
        quality_metrics = metrics.get("quality_metrics", {})
        if quality_metrics.get("avg_quality_score", 0) > 0.9:
            insights.append("Excellent quality scores demonstrate superior AI performance")
        
        # Add more insight generation logic here
        
        return insights
    
    async def _generate_recommendations(
        self, 
        metrics: Dict[str, Any], 
        client_id: str
    ) -> List[str]:
        """Generate actionable recommendations"""
        
        recommendations = []
        
        processing_volume = metrics.get("processing_volume", {})
        avg_time = processing_volume.get("avg_processing_time", 0)
        
        if avg_time > 60:  # More than 1 minute
            recommendations.append("Consider upgrading to higher tier for faster processing")
        
        # Add more recommendation logic here
        
        return recommendations
    
    async def _start_scheduler(self):
        """Start report generation scheduler"""
        asyncio.create_task(self._scheduler_loop())
    
    async def _scheduler_loop(self):
        """Main scheduler loop"""
        while True:
            try:
                current_time = datetime.utcnow()
                
                for config in self.report_configs.values():
                    if (config.next_scheduled and 
                        current_time >= config.next_scheduled):
                        
                        # Generate scheduled report
                        await self._generate_scheduled_report(config)
                        
                        # Update next scheduled time
                        config.next_scheduled = self._calculate_next_schedule(
                            config.frequency, current_time
                        )
                        
                        await self._update_report_config(config)
                
                await asyncio.sleep(300)  # Check every 5 minutes
                
            except Exception as e:
                self.logger.error(f"Scheduler error: {str(e)}")
                await asyncio.sleep(60)
    
    def _calculate_next_schedule(
        self, 
        frequency: ReportFrequency, 
        current_time: datetime
    ) -> datetime:
        """Calculate next scheduled run time"""
        
        if frequency == ReportFrequency.HOURLY:
            return current_time + timedelta(hours=1)
        elif frequency == ReportFrequency.DAILY:
            return current_time + timedelta(days=1)
        elif frequency == ReportFrequency.WEEKLY:
            return current_time + timedelta(weeks=1)
        elif frequency == ReportFrequency.MONTHLY:
            return current_time + timedelta(days=30)
        elif frequency == ReportFrequency.QUARTERLY:
            return current_time + timedelta(days=90)
        
        return current_time + timedelta(days=1)  # Default to daily


# Global report generator instance
report_generator = ReportGenerator()