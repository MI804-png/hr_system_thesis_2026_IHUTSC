"""
Country-specific payroll tax and social contribution rules.
This module provides tax calculation functions for different countries.
"""

from typing import Dict, Tuple


class CountryPayrollRules:
    """Country-specific payroll calculation rules"""

    @staticmethod
    def calculate_hungary(gross_salary: float) -> Dict[str, float]:
        """
        Hungary payroll calculations (2026 rates)
        Employee contributions: 18.5% (15% pension + 3.5% healthcare)
        Employer contributions: 13% social contribution tax
        Personal income tax: 15% flat rate
        """
        # Employee social security (18.5%)
        employee_pension = gross_salary * 0.10  # 10% pension
        employee_healthcare = gross_salary * 0.07  # 7% healthcare
        employee_unemployment = gross_salary * 0.015  # 1.5% unemployment
        
        total_employee_contributions = employee_pension + employee_healthcare + employee_unemployment
        
        # Tax base after employee contributions
        tax_base = gross_salary - total_employee_contributions
        
        # Personal income tax (15%)
        income_tax = tax_base * 0.15
        
        # Net salary
        net_salary = gross_salary - total_employee_contributions - income_tax
        
        # Employer costs (13% social contribution tax)
        employer_contributions = gross_salary * 0.13
        total_cost = gross_salary + employer_contributions
        
        return {
            "gross_salary": gross_salary,
            "employee_pension": employee_pension,
            "employee_healthcare": employee_healthcare,
            "employee_unemployment": employee_unemployment,
            "total_employee_contributions": total_employee_contributions,
            "income_tax": income_tax,
            "net_salary": net_salary,
            "employer_contributions": employer_contributions,
            "total_employer_cost": total_cost,
            "currency": "HUF",
        }

    @staticmethod
    def calculate_usa(gross_salary: float) -> Dict[str, float]:
        """
        USA payroll calculations (federal, simplified)
        Social Security: 6.2% employee + 6.2% employer (up to cap)
        Medicare: 1.45% employee + 1.45% employer
        Federal income tax: progressive (simplified here as 22% average)
        """
        # Employee contributions
        social_security = min(gross_salary * 0.062, 160200 * 0.062)  # 2026 cap estimate
        medicare = gross_salary * 0.0145
        
        # Federal income tax (simplified progressive rate)
        if gross_salary <= 10000:
            federal_tax = gross_salary * 0.10
        elif gross_salary <= 40000:
            federal_tax = 1000 + (gross_salary - 10000) * 0.12
        elif gross_salary <= 85000:
            federal_tax = 4600 + (gross_salary - 40000) * 0.22
        else:
            federal_tax = 14500 + (gross_salary - 85000) * 0.24
        
        total_employee_deductions = social_security + medicare + federal_tax
        net_salary = gross_salary - total_employee_deductions
        
        # Employer contributions
        employer_social_security = min(gross_salary * 0.062, 160200 * 0.062)
        employer_medicare = gross_salary * 0.0145
        employer_contributions = employer_social_security + employer_medicare
        total_cost = gross_salary + employer_contributions
        
        return {
            "gross_salary": gross_salary,
            "social_security": social_security,
            "medicare": medicare,
            "federal_tax": federal_tax,
            "total_employee_deductions": total_employee_deductions,
            "net_salary": net_salary,
            "employer_contributions": employer_contributions,
            "total_employer_cost": total_cost,
            "currency": "USD",
        }

    @staticmethod
    def calculate_uk(gross_salary: float) -> Dict[str, float]:
        """
        UK payroll calculations (2026 estimates)
        National Insurance: 12% employee + 13.8% employer
        Income tax: progressive (20% basic, 40% higher, 45% additional)
        """
        # Personal allowance (tax-free amount)
        personal_allowance = 12570
        
        # Employee National Insurance (12% on earnings above £12,570)
        ni_threshold = 12570
        if gross_salary > ni_threshold:
            employee_ni = (gross_salary - ni_threshold) * 0.12
        else:
            employee_ni = 0
        
        # Income tax (progressive)
        if gross_salary <= personal_allowance:
            income_tax = 0
        elif gross_salary <= 50270:
            income_tax = (gross_salary - personal_allowance) * 0.20
        elif gross_salary <= 125140:
            income_tax = (50270 - personal_allowance) * 0.20 + (gross_salary - 50270) * 0.40
        else:
            income_tax = (50270 - personal_allowance) * 0.20 + (125140 - 50270) * 0.40 + (gross_salary - 125140) * 0.45
        
        total_employee_deductions = employee_ni + income_tax
        net_salary = gross_salary - total_employee_deductions
        
        # Employer National Insurance (13.8% on earnings above threshold)
        if gross_salary > 9100:
            employer_ni = (gross_salary - 9100) * 0.138
        else:
            employer_ni = 0
        
        total_cost = gross_salary + employer_ni
        
        return {
            "gross_salary": gross_salary,
            "employee_ni": employee_ni,
            "income_tax": income_tax,
            "total_employee_deductions": total_employee_deductions,
            "net_salary": net_salary,
            "employer_ni": employer_ni,
            "total_employer_cost": total_cost,
            "currency": "GBP",
        }

    @staticmethod
    def calculate_germany(gross_salary: float) -> Dict[str, float]:
        """
        Germany payroll calculations (2026 estimates)
        Social contributions: ~20% employee + 20% employer
        Income tax: progressive (14%-45%)
        """
        # Employee social contributions
        pension_insurance = gross_salary * 0.093  # 9.3%
        unemployment_insurance = gross_salary * 0.013  # 1.3%
        health_insurance = gross_salary * 0.073  # 7.3%
        care_insurance = gross_salary * 0.0205  # 2.05%
        
        total_employee_contributions = pension_insurance + unemployment_insurance + health_insurance + care_insurance
        
        # Income tax (simplified progressive)
        if gross_salary <= 10908:
            income_tax = 0
        elif gross_salary <= 62810:
            income_tax = ((gross_salary - 10908) * 0.14) + ((gross_salary - 10908) * (gross_salary - 10908) / (62810 - 10908) * 0.095)
        elif gross_salary <= 277826:
            income_tax = 8030 + (gross_salary - 62810) * 0.42
        else:
            income_tax = 98338 + (gross_salary - 277826) * 0.45
        
        # Solidarity surcharge (5.5% of income tax, if applicable)
        solidarity_surcharge = income_tax * 0.055 if income_tax > 972 else 0
        
        total_employee_deductions = total_employee_contributions + income_tax + solidarity_surcharge
        net_salary = gross_salary - total_employee_deductions
        
        # Employer contributions (approximately equal to employee)
        employer_contributions = total_employee_contributions
        total_cost = gross_salary + employer_contributions
        
        return {
            "gross_salary": gross_salary,
            "employee_contributions": total_employee_contributions,
            "income_tax": income_tax,
            "solidarity_surcharge": solidarity_surcharge,
            "total_employee_deductions": total_employee_deductions,
            "net_salary": net_salary,
            "employer_contributions": employer_contributions,
            "total_employer_cost": total_cost,
            "currency": "EUR",
        }

    @staticmethod
    def calculate_generic(gross_salary: float, tax_rate: float = 0.20, social_rate: float = 0.15) -> Dict[str, float]:
        """
        Generic/default payroll calculation for countries not specifically implemented
        Uses configurable tax and social contribution rates
        """
        social_contributions = gross_salary * social_rate
        income_tax = (gross_salary - social_contributions) * tax_rate
        
        total_employee_deductions = social_contributions + income_tax
        net_salary = gross_salary - total_employee_deductions
        
        employer_contributions = gross_salary * social_rate
        total_cost = gross_salary + employer_contributions
        
        return {
            "gross_salary": gross_salary,
            "social_contributions": social_contributions,
            "income_tax": income_tax,
            "total_employee_deductions": total_employee_deductions,
            "net_salary": net_salary,
            "employer_contributions": employer_contributions,
            "total_employer_cost": total_cost,
            "currency": "USD",
        }


def calculate_payroll(country: str, gross_salary: float, **kwargs) -> Dict[str, float]:
    """
    Calculate payroll for a specific country
    
    Args:
        country: Country name (e.g., "Hungary", "USA", "UK", "Germany")
        gross_salary: Gross salary amount
        **kwargs: Additional parameters for generic calculation (tax_rate, social_rate)
    
    Returns:
        Dictionary with payroll breakdown including net salary, taxes, and contributions
    """
    country_normalized = country.strip().lower() if country else ""
    
    if country_normalized in ["hungary", "hun", "hu"]:
        return CountryPayrollRules.calculate_hungary(gross_salary)
    elif country_normalized in ["usa", "united states", "us"]:
        return CountryPayrollRules.calculate_usa(gross_salary)
    elif country_normalized in ["uk", "united kingdom", "england", "britain", "gb"]:
        return CountryPayrollRules.calculate_uk(gross_salary)
    elif country_normalized in ["germany", "deutschland", "de"]:
        return CountryPayrollRules.calculate_germany(gross_salary)
    else:
        # Generic calculation for other countries
        tax_rate = kwargs.get("tax_rate", 0.20)
        social_rate = kwargs.get("social_rate", 0.15)
        return CountryPayrollRules.calculate_generic(gross_salary, tax_rate, social_rate)


def get_minimum_wage(country: str) -> Dict[str, float]:
    """Get minimum wage for a country"""
    minimums = {
        "hungary": {"monthly": 266800, "hourly": 1580, "currency": "HUF"},
        "usa": {"monthly": 1256, "hourly": 7.25, "currency": "USD"},  # Federal minimum
        "uk": {"monthly": 2044, "hourly": 11.44, "currency": "GBP"},
        "germany": {"monthly": 2054, "hourly": 12.41, "currency": "EUR"},
    }
    
    country_normalized = country.strip().lower() if country else ""
    
    for key, value in minimums.items():
        if country_normalized in key or key in country_normalized:
            return value
    
    return {"monthly": 0, "hourly": 0, "currency": "USD"}
