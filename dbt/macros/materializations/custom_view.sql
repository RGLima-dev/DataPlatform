{% materialization custom_view, adapter='athena' %}

    {% set target_relation = this.incorporate(type='view') %}

    {{ log("Executing our custom materialization", info=True) }}

    {% call statement('main', auto_begin=False) %}

        CREATE OR REPLACE VIEW {{ target_relation }} AS
        {{ sql }}

    {% endcall %}

    {{ return({'relations': [target_relation]}) }}

{% endmaterialization %}