.. |user_case_bc| replace:: ``📁custom-building-categories``

Optional changes for custom building categories
===============================================

All the files listed in :ref:`Custom building category <custom building category>` must include the new building categories. This document describes input files where it is optional to add new building categories. These files include   |improvement_building_upgrade_ref|, |energy_need_behaviour_factor_ref|, ``calibrate_heating_rv.csv`` and ``calibrate_energy_consumption.csv``. If the new building categories are not added to these files, the default values will be used.




Building condition improvements
-------------------------------

The new building categories are already covered by |improvement_building_upgrade_ref| using the ``default`` building category. There is
no need to add the new building categories to this file unless you want to define specific improvements

.. tabs::

   .. tab:: formatted table

      .. csv-table:: Content improvement_building_upgrade.csv
          :file: ../_static/user_case/custom_building_category/improvement_building_upgrade.csv
          :header-rows: 1



Behaviour factor
----------------

Behaviour factor already defines values by using ``residential`` and ``non_residential``. Any missing combination of
building category, building code an purpose missing in this file will have the behaviour factor set to ``1.0``.


.. tabs::

   .. tab:: formatted table

      .. csv-table:: Content energy_need_behaviour_factor.csv

         :header: building_category,building_code,purpose,behaviour_factor,start_year,end_year
            residential,default,default,1,2020,
            house,PRE_TEK49+TEK69+TEK87+TEK49+TEK97,default,0.9,2020,
            house,default,lighting,0.85,2020,
            non_residential,default,default,1.06,2020,
            retail,default,electrical_equipment,2,2020,


If you want ``terraced_house`` to have the same behaviour factor as ``house`` you can replace ``house`` with ``house+terraced_house`` in the building_category column of |energy_need_behaviour_factor_ref| in |user_case_bc|. The file should then look like the example below.

.. tabs::

   .. tab:: formatted table

      You should be able to paste the content of this table into |energy_need_behaviour_factor_ref| when using Excel

      .. csv-table:: Content energy_need_behaviour_factor.csv
          :file: ../_static/user_case/custom_building_category/energy_need_behaviour_factor.csv
          :header-rows: 1

   .. tab:: raw csv

      You can add the raw csv content at the end of |energy_need_behaviour_factor_ref| using notepad or a similar text editor.

        .. literalinclude:: ../_static/user_case/custom_building_category/energy_need_behaviour_factor.csv
           :language: csv

   .. tab:: Download

      Download `energy_need_behaviour_factor.csv <../_static/user_case/custom_building_category/energy_need_behaviour_factor.csv>`_.



heating_rv
----------
The factor column in ``🧾calibrate_heating_rv.csv`` is used adjust the energy need for heating in the model. The file is
part of ebm's calibration process.

The default factor is 1.0.


.. important::
    The excel format file ``📊calibrate_heating_rv.xlsx`` is used instead of ``🧾calibrate_heating_rv.csv`` if it is present in |user_case_bc|. If you want to use the csv file instead, you can rename or remove the xlsx file.

.. tabs::

   .. tab:: formatted table

      .. csv-table:: Content calibrate_heating_rv.csv
          :file: ../_static/user_case/custom_building_category/calibrate_heating_rv.csv
          :header-rows: 1




energy consumption
------------------

``🧾calibrate_energy_consumption.csv`` is used to adjust a given heating system's share in favour of another.

``prison`` is covered by ``non_residential`` and does not need to be added. If you want ``terraced_house`` to have the same calibration factor as ``house``, you can replace ``house`` with ``house+terraced_house`` in the building_category column of ``🧾calibrate_energy_consumption.csv`` in |user_case_bc|. The file should then look like the example below.

 ``🧾calibrate_energy_consumption.csv`` is part of ebm's calibration process.


.. important::
    The excel format file ``📊calibrate_energy_consumption.xlsx`` is preferred when present in |user_case_bc|.


.. tabs::

   .. tab:: Summary

      .. csv-table:: Content calibrate_energy_consumption.csv

         :header: building_category,to,from,factor
            house+terraced_house,Electric boiler,Electricity,1
            house+terraced_house,DH,Electricity - Bio,0.45
            house+terraced_house,Electricity,HP - Bio - Electricity,0.9
            house+terraced_house,Electricity,HP - Electricity,1
            house+terraced_house,Gas,HP - Electricity,1
            house+terraced_house,Electricity - Bio,Electricity,0.81
            house+terraced_house,Electricity - Bio,HP - Electricity,0.75
            house+terraced_house,HP - Bio - Electricity,Electricity - Bio,0.95
            house+terraced_house,DH - Bio,Electricity,1
            house+terraced_house,HP - Bio - Electricity,Electricity,0.98
            house+terraced_house,HP - Electricity,Electricity,1
            house+terraced_house,HP Central heating - Bio,Electric boiler,1
            house+terraced_house,HP Central heating - Electric boiler,Electric boiler,0.5
            house+terraced_house,HP Central heating - Gas,Electric boiler,1
            house+terraced_house,Electric boiler - Solar,Electric boiler,1
            apartment_block,Electric boiler,HP Central heating - Electric boiler,0.4
            …,…,…,…

   .. tab:: formatted table

      .. csv-table:: Content calibrate_energy_consumption.csv
          :file: ../_static/user_case/custom_building_category/calibrate_energy_consumption.csv
          :header-rows: 1

   .. tab:: Download

      Download `calibrate_energy_consumption.csv <../_static/user_case/custom_building_category/calibrate_energy_consumption.csv>`_.

Re-run the model
----------------

.. code-block:: powershell

   ebm --input=custom-building-categories --open


.. tip::
   EBM will open the result automatically when use use the option ``--open``



.. |date| date::

Last Updated on |date|.

Version: |version|.
