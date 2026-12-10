import io
import os
import pathlib

import numpy as np
import pandas as pd
import pytest

from ebm.energy_consumption import calibrate_heating_systems

_COLUMNS_TO_CHECK = ['building_category', 'building_code', 'year', 'heating_systems', 'heating_system_share']

def test_heating_system_calibration_keep_uncalibrated_heating_systems_in_frame():
    """
    Make sure any heating system value in the original dataframe remains untouched when no related calibration is
    present. In this case DH - Gas should be kept as is in the result.

    """
    df = pd.read_csv(io.StringIO("""building_category,building_code,year,heating_systems,heating_system_share
house,TEK07,2023,DH,0.5
house,TEK07,2023,DH-Bio,0.25
house,TEK07,2023,DH-Gas,0.25
""".strip()))

    cal = pd.read_csv(io.StringIO("""building_category,to,factor,from
house,DH,1.1,DH-Bio
    """.strip()))

    result = calibrate_heating_systems(df, cal)[_COLUMNS_TO_CHECK]
    expected = pd.read_csv(io.StringIO("""building_category,building_code,year,heating_systems,heating_system_share
house,TEK07,2023,DH,0.55
house,TEK07,2023,DH-Bio,0.20
house,TEK07,2023,DH-Gas,0.25
""".strip()))

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_heating_system_calibration_reduce_other_type():
    df = pd.read_csv(io.StringIO("""building_category,building_code,heating_system_share,heating_systems,year
apartment_block,TEK07,0.5,Electricity,2023
apartment_block,TEK07,0.5,Gas,2023
house,TEK07,0.5,DH,2023
house,TEK07,0.5,DH-Bio,2023
house,TEK07,1.0,Electrical boiler,2023
""".strip()))

    cal = pd.read_csv(io.StringIO("""building_category,to,factor,from
apartment_block,Electricity,1.1,Gas
apartment_block,Electricity,1,Electrical boiler
house,DH-Bio,2,DH
    """.strip()))

    result = calibrate_heating_systems(df, cal)[_COLUMNS_TO_CHECK]
    expected = pd.read_csv(io.StringIO("""building_category,building_code,year,heating_systems,heating_system_share
apartment_block,TEK07,2023,Electricity,0.55
apartment_block,TEK07,2023,Gas,0.45
house,TEK07,2023,DH,0.0
house,TEK07,2023,DH-Bio,1.0
house,TEK07,2023,Electrical boiler,1.0
""".strip()))

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_heating_system_calibration_can_add_to_duplicate_to_value():
    """

    """
    df = pd.read_csv(io.StringIO("""building_category,building_code,year,heating_systems,heating_system_share
house,TEK07,2023,DH-Ingen,0.50
house,TEK07,2023,DH-Bio,0.25
house,TEK07,2023,DH-Gas,0.25
""".strip()))

    cal = pd.read_csv(io.StringIO("""building_category,to,factor,from
house,DH-Ingen,1.1,DH-Bio
house,DH-Ingen,1.1,DH-Gas
    """.strip()))

    result = calibrate_heating_systems(df, cal)[_COLUMNS_TO_CHECK].reset_index(drop=True)
    expected = pd.read_csv(io.StringIO("""building_category,building_code,year,heating_systems,heating_system_share
house,TEK07,2023,DH-Bio,0.2
house,TEK07,2023,DH-Gas,0.2
house,TEK07,2023,DH-Ingen,0.6
""".strip()))

    # Alternative/correct non-parallel result:
    # Bolig, house, TEK07, 0.30, DH, 0.95, Elec, 0.05
    # Bolig, house, TEK07, 0.15, DH, 0.95, Gas, 0.05

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_heating_system_calibration_works_with_no_calibration():
    """
    When no factor are provided to calibrate_heating_system, simply return the original dataframe
    """

    df = pd.read_csv(io.StringIO("""
building_category,building_code,heating_system_share,heating_systems,year
house,TEK07,0.5,DH-Ingen,2023
house,TEK07,0.25,DH-Bio,2023
house,TEK07,0.25,DH-Gas,2023
""".strip()))

    cal = pd.DataFrame(data=[], columns=['building_category', 'to', 'factor', 'from'])

    result = calibrate_heating_systems(df, cal)

    assert result['building_category'].to_list() == [
        'house',
        'house',
        'house',
    ]
    assert result['building_code'].to_list() == [
        'TEK07',
        'TEK07',
        'TEK07',
    ]
    assert result['heating_systems'].to_list() == [
        'DH-Ingen',
        'DH-Bio',
        'DH-Gas',
    ]
    assert result['year'].to_list() == [
        2023,
        2023,
        2023,
    ]
    assert result['heating_system_share'].to_list() == [
        0.5,
        0.25,
        0.25,
    ]
    assert result['add'].to_list() == pytest.approx([
        np.nan,
        np.nan,
        np.nan,
    ], nan_ok=True)

    assert result['sub'].to_list() == [
        0.0,
        0.0,
        0.0,
    ]



@pytest.mark.skipif(not pathlib.Path('C:/Users/kenord/pyc/workspace').is_dir(), reason='Require special environment')
def test_heating_system_calibration_round_values_within_specification():
    """
    When no factor are provided to calibrate_heating_system, simply return the original dataframe
    """
    pd.set_option('display.precision', 15)
    os.chdir('C:/Users/kenord/pyc/workspace')
    df = pd.read_csv('kalibrering/heating_systems_shares_start_year.csv')
    cal = pd.read_csv('kalibrering/calibrate_energy_consumption.csv')
    # cal = pd.DataFrame(data=[['heis', 'DH', 100.0, 'DH - Bio']], columns=['building_category', 'to', 'factor', 'from'])
    df = df[df['building_category'] == 'house']
    df_shares = df.groupby(by=['building_category', 'building_code', 'year']).sum().heating_system_share
    for idx, heating_system_share in df_shares.items():
        assert round(heating_system_share, 12) == 1.0, f'{idx} {heating_system_share=} expected=1.0'

    cal = cal[cal['building_category'] == 'house']
    result = calibrate_heating_systems(df, cal)
    #assert isinstance(result, pd.DataFrame)

    summed_result = result.groupby(by=['building_category', 'building_code']).sum()

    for idx, heating_system_share in summed_result.heating_system_share.items():
        assert round(heating_system_share, 12) == 1.0, f'{idx} {heating_system_share=} expected=1.0'


def test_heating_system_calibration_preserve_building_code():
    """

    """
    df = pd.read_csv(io.StringIO("""building_category,building_code,year,heating_systems,heating_system_share
house,TEK07,2023,DH-Ingen,0.50
house,TEK07,2023,DH-Bio,0.25
house,TEK10,2023,DH-Ingen,0.50
house,TEK10,2023,DH-Bio,0.25
house,TEK10,2024,DH-Bio,0.25
""".strip()))

    cal = pd.read_csv(io.StringIO("""building_category,to,factor,from
house,DH-Ingen,1.1,DH-Bio
    """.strip()))
    # house,DH-Ingen,1.1,DH-Gas
    result = calibrate_heating_systems(df, cal)[_COLUMNS_TO_CHECK].reset_index(drop=True)
    expected = pd.read_csv(io.StringIO("""building_category,building_code,year,heating_systems,heating_system_share
house,TEK07,2023,DH-Bio,0.2
house,TEK07,2023,DH-Ingen,0.55
house,TEK10,2023,DH-Bio,0.2
house,TEK10,2023,DH-Ingen,0.55
house,TEK10,2024,DH-Bio,0.25
""".strip()))

    # Alternative/correct non-parallel result:
    # Bolig, house, TEK07, 0.30, DH, 0.95, Elec, 0.05
    # Bolig, house, TEK07, 0.15, DH, 0.95, Gas, 0.05

    pd.testing.assert_frame_equal(result, expected, check_like=True)


@pytest.mark.skipif(not pathlib.Path('C:/Users/kenord/pyc/workspace').is_dir(), reason='Require special environment')
def test_heating_system_calibration_add_5_percent():
    """
    When no factor are provided to calibrate_heating_system, simply return the original dataframe
    """
    os.chdir('C:/Users/kenord/pyc/workspace')
    df = pd.read_csv(io.StringIO("""
building_category,building_code,heating_systems,year,heating_system_share
house,TEK07,Electricity,2023,0.05219849068043661
house,TEK07,Electric boiler,2023,0.01305000630802345
house,TEK07,DH,2023,0.02133151135658332
house,TEK07,DH - Bio,2023,0.007658006683126974
house,TEK07,Electric boiler - Solar,2023,0.0003008594060781025
house,TEK07,Electricity - Bio,2023,0.2247326376682366
house,TEK07,Gas,2023,0.008896825922106484
house,TEK07,HP - Bio - Electricity,2023,0.5649908788840202
house,TEK07,HP - Electricity,2023,0.09929473189808154
house,TEK07,HP Central heating - Electric boiler,2023,0.003815290330247105
house,TEK07,HP Central heating - Gas,2023,0.00373076086305975
"""))
    cal = pd.read_csv(io.StringIO("""building_category,to,from,factor
house,Electric boiler,Electricity,1.05"""))

    df = df[df['building_category'] == 'house']
    cal = cal[cal['building_category'] == 'house']
    result = calibrate_heating_systems(df, cal)[_COLUMNS_TO_CHECK]
    # assert df.sum().heating_system_share == 1.0
    expected = pd.read_csv(io.StringIO("""building_category,building_code,year,heating_systems,heating_system_share
house,TEK07,2023,DH,0.02133
house,TEK07,2023,DH - Bio,0.00766
house,TEK07,2023,Electric boiler,0.013702506623424622
house,TEK07,2023,Electric boiler - Solar,0.00030
house,TEK07,2023,Electricity,0.05154599036503544
house,TEK07,2023,Electricity - Bio,0.22473
house,TEK07,2023,Gas,0.008896825922106484
house,TEK07,2023,HP - Bio - Electricity,0.5649908788840202
house,TEK07,2023,HP - Electricity,0.09929473189808154
house,TEK07,2023,HP Central heating - Electric boiler,0.003815290330247105
house,TEK07,2023,HP Central heating - Gas,0.00373076086305975""".strip()))

    assert 0.9999999 < float(result.groupby(by=['building_category', 'building_code']).sum().heating_system_share.iloc[0]) < 1.000001
    pd.testing.assert_frame_equal(result, expected, check_like=True, atol=1e-5)


def test_heating_system_calibration_reduce_single_building_category():
    df = pd.read_csv(io.StringIO("""building_category,building_code,heating_system_share,heating_systems,year
apartment_block,TEK07,1.0,Electric boiler,2023
apartment_block,TEK07,2.0,Electricity,2023
apartment_block,TEK07,3.0,Gas,2023
apartment_block,TEK07,4.0,DH,2023
""".strip()))

    cal = pd.read_csv(io.StringIO("""building_category,to,factor,from
apartment_block,Electric boiler,1.5,Electricity
apartment_block,Electricity,1.0,Electricity
apartment_block,Gas,1.0,Electricity
apartment_block,DH,1.0,Electricity
apartment_block,Bio,1.0,Electricity
    """.strip()))

    result = calibrate_heating_systems(df, cal)[_COLUMNS_TO_CHECK]
    expected = pd.read_csv(io.StringIO("""building_category,building_code,year,heating_systems,heating_system_share
apartment_block,TEK07,2023,DH,4.0
apartment_block,TEK07,2023,Electric boiler,1.5
apartment_block,TEK07,2023,Electricity,1.5
apartment_block,TEK07,2023,Gas,3.0
""".strip()))

    pd.testing.assert_frame_equal(result, expected)


def test_calibration_when_factor_is_zero():
    df = pd.read_csv(io.StringIO("""building_category,building_code,heating_systems,year,heating_system_share
house,TEK49,Electricity,2023,0.3
house,TEK49,DH,2023,0.2
house,TEK49,DH - Bio,2023,0.1
house,TEK49,Electric boiler,2023,0.05
house,TEK49,Electric boiler - Solar,2023,0.05
house,TEK49,Electricity - Bio,2023,0.05
house,TEK49,HP - Bio - Electricity,2023,0.14
house,TEK49,HP - Electricity,2023,0.049
house,TEK49,HP Central heating - Electric boiler,2023,0.05
house,TEK49,HP Central heating - Gas,2023,0.01
house,TEK49,Gas,2023,0.001
apartment_block,TEK49,DH,2023,0.2067590404511288
apartment_block,TEK49,DH - Bio,2023,0.003394660630861671
apartment_block,TEK49,Electric boiler,2023,0.03403467404707875
apartment_block,TEK49,Electric boiler - Solar,2023,0.0003390668680222294
apartment_block,TEK49,Electricity,2023,0.4560101624930742
apartment_block,TEK49,Electricity - Bio,2023,0.1128016818166627
apartment_block,TEK49,Gas,2023,0.02054242374431415
apartment_block,TEK49,HP - Electricity,2023,0.007304631698217375
apartment_block,TEK49,HP Central heating - Bio,2023,0.008664794451257389
apartment_block,TEK49,HP Central heating - Electric boiler,2023,0.1487089355849942
apartment_block,TEK49,HP Central heating - Gas,2023,0.001439928214388532""".strip()))

    cal = pd.read_csv(io.StringIO("""building_category,to,factor,from
house,Gas,0,Electricity
apartment_block,Gas,0,Electric boiler
        """.strip()))
    result = calibrate_heating_systems(df, cal).set_index(['building_category', 'building_code', 'year', 'heating_systems'])

    assert result.loc[('house', 'TEK49', 2023, 'Electricity'), 'heating_system_share'] == 0.301
    assert result.loc[('house', 'TEK49', 2023, 'DH'), 'heating_system_share'] == 0.2
    assert result.loc[('house', 'TEK49', 2023, 'DH - Bio'), 'heating_system_share'] == 0.1
    assert result.loc[('house', 'TEK49', 2023, 'Electric boiler'), 'heating_system_share'] == 0.05
    assert result.loc[('house', 'TEK49', 2023, 'Electric boiler - Solar'), 'heating_system_share'] == 0.05
    assert result.loc[('house', 'TEK49', 2023, 'Electricity - Bio'), 'heating_system_share'] == 0.05
    assert result.loc[('house', 'TEK49', 2023, 'HP - Bio - Electricity'), 'heating_system_share'] == 0.14
    assert result.loc[('house', 'TEK49', 2023, 'HP - Electricity'), 'heating_system_share'] == 0.049
    assert result.loc[('house', 'TEK49', 2023, 'HP Central heating - Electric boiler'), 'heating_system_share'] == 0.05
    assert result.loc[('house', 'TEK49', 2023, 'HP Central heating - Gas'), 'heating_system_share'] == 0.01
    assert result.loc[('house', 'TEK49', 2023, 'Gas'), 'heating_system_share'] == 0.0

    assert result.loc[('apartment_block', 'TEK49', 2023, 'Gas'), 'heating_system_share'] == 0.0
    assert result.loc[('apartment_block', 'TEK49', 2023, 'Electric boiler'), 'heating_system_share'].round(12) == 0.054577097791

    assert result.loc[('house', 'TEK49', 2023, slice(None)), 'heating_system_share'].sum() == 1.0
    assert result.loc[('apartment_block', 'TEK49', 2023, slice(None)), 'heating_system_share'].sum().round(12) == 1.0




@pytest.mark.parametrize(('column', 'expected_values'), [
    ('heating_system_share', [0.1, 0.65, 0.25, 0.0]),
    ('add', [np.nan, np.nan, -0.25, -0.2]),
    ('sub', [0.0, 0.45, 0.0, 0.0]),
    ('change', [0.0, 0.45, -0.25, -0.2]),
    ('original_share', [0.1, 0.2, 0.5, 0.2]),
])
def test_heating_system_calibration_return_expected_columns(column, expected_values):
    df = pd.read_csv(io.StringIO("""building_category,building_code,heating_system_share,heating_systems,year
apartment_block,TEK07,0.1,DH,2023
apartment_block,TEK07,0.2,Electric boiler,2023
apartment_block,TEK07,0.5,Electricity,2023
apartment_block,TEK07,0.2,Gas,2023
""".strip()))

    cal = pd.read_csv(io.StringIO("""building_category,to,factor,from
apartment_block,Electricity,0.5,Electric boiler
apartment_block,Gas,0.0,Electric boiler
    """.strip()))

    result = calibrate_heating_systems(df, cal)
    expected = pd.read_csv(io.StringIO("""building_category,building_code,year,heating_systems
apartment_block,TEK07,2023,DH
apartment_block,TEK07,2023,Electric boiler
apartment_block,TEK07,2023,Electricity
apartment_block,TEK07,2023,Gas
""".strip()))

    pd.testing.assert_frame_equal(result[['building_category', 'building_code', 'year', 'heating_systems']], expected)

    assert column in result.columns, f"Expected column '{column}' not found in result columns: {result.columns}"
    assert result[column].to_list() == pytest.approx(expected_values, rel=1e-8, nan_ok=True)


def test_heating_system_calibration_handle_missing_heating_systems():
    df = pd.read_csv(io.StringIO("""building_category,building_code,heating_system_share,heating_systems,year
apartment_block,TEK07,0.4,DH,2023
apartment_block,TEK07,0.6,Electricity,2023
""".strip()))

    cal = pd.read_csv(io.StringIO("""building_category,to,factor,from
apartment_block,Electricity,0.1,Electric boiler
apartment_block,Electric boiler,0.2,DH
    """.strip()))
    cal = pd.DataFrame(data=[], columns=['building_category', 'to', 'factor', 'from'])

    result = calibrate_heating_systems(df, cal)[_COLUMNS_TO_CHECK]
    expected = pd.read_csv(io.StringIO("""building_category,building_code,year,heating_systems,heating_system_share
apartment_block,TEK07,2023,DH,0.4
apartment_block,TEK07,2023,Electricity,0.6
""".strip()))

    pd.testing.assert_frame_equal(result, expected)


@pytest.mark.parametrize(('key', 'expected_share'), [
                         pytest.param('from', 0.0),
                         pytest.param('to', 1.0),
])
def test_heating_system_calibration_when_calibration_from_factor_is_greater_than_value(key, expected_share):
    df = pd.DataFrame([
        ['house', 'TEK07', 2023, 'to', 0.5],
        ['house', 'TEK07', 2023, 'from', 0.5],
    ], columns=['building_category', 'building_code', 'year', 'heating_systems', 'heating_system_share'])
    cal = pd.DataFrame([
        ['house', 'to', 10.0, 'from'],
    ], columns=['building_category', 'to', 'factor', 'from'])

    result = calibrate_heating_systems(df, cal)

    donor_share = result.loc[result.heating_systems == key, 'heating_system_share'].item()
    assert donor_share == pytest.approx(expected_share)


def test_heating_system_calibration_scales_competing_transfers_to_available_share():
    df = pd.DataFrame([
        ['house', 'TEK07', 2023, 'receiver_a', 0.3],
        ['house', 'TEK07', 2023, 'receiver_b', 0.4],
        ['house', 'TEK07', 2023, 'donor', 0.3],
    ], columns=['building_category', 'building_code', 'year', 'heating_systems', 'heating_system_share'])
    cal = pd.DataFrame([
        ['house', 'receiver_a', 3.0, 'donor'],
        ['house', 'receiver_b', 3.0, 'donor'],
    ], columns=['building_category', 'to', 'factor', 'from'])

    result = calibrate_heating_systems(df, cal).set_index('heating_systems')['heating_system_share']

    assert result['receiver_a'] == pytest.approx(0.3 + 0.6 * 3 / 14)
    assert result['receiver_b'] == pytest.approx(0.4 + 0.8 * 3 / 14)
    assert result['donor'] == pytest.approx(0.0)
    assert result.sum() == pytest.approx(1.0)


if __name__ == "__main__":
    import sys
    pytest.main([sys.argv[0]])
