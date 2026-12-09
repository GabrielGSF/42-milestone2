/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_list_remove_if.c                                :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: device935 <device935@student.42.fr>        +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/04 08:06:23 by device935         #+#    #+#             */
/*   Updated: 2026/12/04 11:11:43 by device935        ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "ft_list.h"
#include <stdlib.h>

void    ft_list_remove_if(t_list **begin_list, void *data_ref, int (*cmp)())
{
    t_list *prev;
    t_list *current;
    t_list *tmp;

    prev = 0;
    current = *begin_list;
    while (current)
    {
        if (cmp(current->data, data_ref) == 0)
        {
            tmp = current->next;
            if (prev)
                prev->next = tmp;
            else
                *begin_list = tmp;
            free(current);
            current = tmp;
        }
        else
        {
            prev = current;
            current = current->next;
        }
    }
}