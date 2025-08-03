def get_component_property(component_properties):
    component_property_list = []
    component_property = {}
    for cProperty in component_properties:
        component_property['field_name'] = cProperty['field_name']
        component_property['field_type'] = cProperty['field_type']
        component_property_list.append(component_property)

    return component_property_list