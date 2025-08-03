from django.utils.datastructures import MultiValueDict


def get_cleaned_data(post_group, files_group, none_removed_files_group_dict, group_form_class, request):
    if post_group:
        first_key = next(iter(post_group))
        first_value = post_group[first_key]
    else:
        first_key = next(iter(files_group))
        first_value = files_group[first_key]
    files_group_multi = MultiValueDict()
    group_list = []
    data = {}

    for key, files in none_removed_files_group_dict.items():
        for file in files:
            files_group_multi.appendlist(key, file)
    form_group = group_form_class(request.POST, files_group_multi)
    valid_group = form_group.is_valid()

    for i in range(0, len(first_value)):
        if len(post_group) != 0 and len(files_group) != 0:
            data = {
                **{k: v[i] for k, v in post_group.items()},
                **{k: v[i] for k, v in files_group.items()}
            }
        elif len(post_group) == 0 and len(files_group) != 0:
            data = {
                **{k: v[i] for k, v in files_group.items()}
            }
        elif len(post_group) != 0 and len(files_group) == 0:
            data = {
                **{k: v[i] for k, v in post_group.items()},
            }

        if valid_group:
            group_list.append(data)
            form_group.cleaned_data = group_list


    return form_group