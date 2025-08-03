from rest_framework import serializers
from project.models import Project
from menu.models import Menu
from component.models import ComponentMapping
from content.models import ContentData
from external.exclude import exclude_list

class ComponentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComponentMapping
        exclude = exclude_list

class ContentDataSerializer(serializers.ModelSerializer):
    lang = serializers.CharField(source='lang.name')
    # component = serializers.SerializerMethodField()
    #
    # def get_component(self, obj):
    #     component_obj = ComponentMapping.objects.filter(id=obj.component.id).first()
    #     return ComponentSerializer(component_obj, many=False, context=self.context).data

    class Meta:
        model = ContentData
        exclude = exclude_list + ["menu", "component"]


class MenuSerializer(serializers.ModelSerializer):
    component = serializers.SerializerMethodField()

    def get_component(self, obj):
        component_list = []
        content_qs = ContentData.objects.filter(menu=obj.id)
        component_ids = set(content_qs.values_list('component', flat=True))
        component_qs = ComponentMapping.objects.filter(id__in=component_ids)
        for component in component_qs:
            content = content_qs.filter(component=component.id)
            component_dict = {
                "component_name": component.component_name,
                "component_type": f"{component.project.full_name} based component" if component.project else "Global Component",
                "content": ContentDataSerializer(content, many=True).data
            }
            component_list.append(component_dict)

        return component_list

        # component = {}
        # component_list = []
        # content_qs = ContentData.objects.filter(menu=obj.id)
        # component_ids = set(content_qs.values_list('component__id', flat=True))
        # component_qs = ComponentMapping.objects.filter(id__in=component_ids)
        # for component in component_qs:
        #     content_qs = content_qs.filter(component=component.id)
        #     component = {
        #         "component_name": component.component_name,
        #         "content": ContentDataSerializer(content_qs, many=True, context=self.context).data
        #     }
        #     component_list.append(component)
        # return component


    class Meta:
        model = Menu
        exclude = exclude_list + ['project']

class ProjectSerializer(serializers.ModelSerializer):
    category = serializers.CharField(source='category.category_name')
    menu = serializers.SerializerMethodField()

    def get_menu(self, obj):
        queryset = Menu.objects.filter(project=obj.id, is_published=True)
        content = self.context
        return MenuSerializer(queryset, many=True, context=content['request']).data


    class Meta:
        model = Project
        exclude = exclude_list + ["api_key", "secret_key"]

