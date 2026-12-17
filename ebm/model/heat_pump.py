from loguru import logger
import pandas as pd

from ebm.energy_consumption import HEAT_PUMP, HP_ENERGY_SOURCE


def air_source_heat_pump(heating_systems_parameters: pd.DataFrame):
    """Prepare space-heating parameters for air-to-air heat pumps.

    Parameters
    ----------
    heating_systems_parameters : pandas.DataFrame
        Heating-system parameters with ``heating_system``, ``load_share``,
        and ``heating_system_share`` columns. The input is not modified.

    Returns
    -------
    pandas.DataFrame
        Rows with ``heating_system`` equal to ``"HP"``, labeled with
        ``purpose`` as ``"heating_rv"`` and ``hp_source`` as
        ``"Heat pump air-air"``. ``pump_factor`` is the product of
        ``load_share`` and ``heating_system_share``.

    Notes
    -----
    This function reimplements the air-source heat-pump handling in
    :meth:`ebm.energy_consumption.EnergyConsumption.adjust_heat_pump`.
    """
    df = heating_systems_parameters.copy()
    el_slice = df[df['heating_system'] == 'HP'].index
    df.loc[el_slice, 'pump_factor'] = df.loc[el_slice, 'load_share'] * df.loc[el_slice, 'heating_system_share']
    df.loc[el_slice, HP_ENERGY_SOURCE] = 'Heat pump air-air'
    df.loc[el_slice, 'purpose'] = 'heating_rv'

    return  df.query('heating_system=="HP"')

def district_heating_heat_pump(heating_systems_parameters: pd.DataFrame):
    logger.warning('district_heating_heat_pump is deprecated. Use water_source_heat_pump instead.')
    return water_source_heat_pump(heating_systems_parameters)

def water_source_heat_pump(heating_systems_parameters: pd.DataFrame):
    """Prepare space-heating and hot-water parameters for central heat pumps.

    Parameters
    ----------
    heating_systems_parameters : pandas.DataFrame
        Heating-system parameters with ``heating_system``, ``load_share``,
        and ``heating_system_share`` columns. The input is not modified.

    Returns
    -------
    pandas.DataFrame
        Rows with ``heating_system`` equal to ``"HP Central heating"``,
        expanded to one row per ``purpose`` (``"heating_rv"`` and
        ``"heating_dhw"``). ``hp_source`` is ``"Heat pump central heating"``.
        For space heating, ``pump_factor`` is the product of ``load_share``
        and ``heating_system_share``. For domestic hot water, it is
        ``heating_system_share`` alone.

    Notes
    -----
    This function reimplements the water-source heat-pump handling in
    :meth:`ebm.energy_consumption.EnergyConsumption.adjust_heat_pump`.
    """
    df = heating_systems_parameters.copy()
    vann_slice = df[df['heating_system'] == 'HP Central heating'].index
    df.loc[vann_slice, 'pump_factor'] = df.loc[vann_slice, 'load_share'] * df.loc[vann_slice, 'heating_system_share']
    df.loc[vann_slice, HP_ENERGY_SOURCE] = 'Heat pump central heating'
    df.loc[vann_slice, 'purpose'] = 'heating_rv,heating_dhw'
    df = df.assign(**{'purpose': df['purpose'].str.split(',')}).explode('purpose')
    df = df.assign(pump_factor=df.loc[:, 'heating_system_share'].where(df['purpose'] == 'heating_dhw', df.loc[:, 'load_share'] * df.loc[:, 'heating_system_share']))
    return df.query('heating_system=="HP Central heating"')


def heat_pump_production(energy_need, air_air, district_heating):
    df_en = energy_need.copy()
    df_hp = pd.concat([air_air, district_heating])

    df = pd.merge(left=df_en,
                  left_on=['building_category', 'building_code', 'purpose', 'year'],
                  right=df_hp,
                  right_on=['building_category', 'building_code', 'purpose', 'year'])


    df[HEAT_PUMP] = df.energy_requirement * df.pump_factor

    return df


def heat_prod_hp(production: pd.DataFrame, group_by:list|None=None) -> pd.DataFrame:
    grouping = ['building_group', 'year'] if not group_by else group_by
    production.loc[production['building_category'].isin(['house', 'apartment_block']), 'building_group'] = 'Residential'
    production.loc[production['building_group'] != 'Residential', 'building_group'] = 'Non-residential'
    return production.groupby(by=grouping+['hp_source']).agg({'RV_HP': 'sum'}) / 1_000_000


def heat_prod_hp_wide(production: pd.DataFrame) -> pd.DataFrame:
    """
    Change transform the result of production into heat_prod_hp wide format with years as columns.

    Parameters
    ----------
    production : pd.DataFrame
        Containing year, building_group, hp_source

    Returns
    -------
    pd.DataFRame
        heat_prod_hp in wide format

    Notes
    -----
    The function will modify the original dataframe by adding an RV_HP column
    """
    df = heat_prod_hp(production)
    wide = df.reset_index().pivot(columns=['year'], index=['building_group', 'hp_source'], values=['RV_HP']).reset_index()
    wide.columns = ['building_group', 'hp_source'] + [c for c in wide.columns.get_level_values(1)[2:]]

    category_order = {'Residential': 100, 'Holiday homes': 200, 'Non-residential': 300}
    hp_source = {'Heat pump air-air': 24, 'Heat pump central heating': 25}
    wide = wide.sort_values(by=['building_group', 'hp_source'],
                        key=lambda x: x.map(category_order) if x.name == 'building_group' else x.map(
                            hp_source) if x.name == 'hp_source' else x)

    return wide
